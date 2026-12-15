"""Resample UE's five overlapping perspective views to an upper hemisphere."""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / 'Saved/Jianbo'
FACES = ROOT / 'probe'
WIDTH, HEIGHT = 4096, 1024


def bake():
    # +X towards the stage, +Y right, +Z up. The zenith camera's up is -X.
    inputs = []
    for face in range(5):
        source = FACES / f'JinCi_Dome{face}.png'
        assert source.stat().st_mtime_ns > (FACES / 'started').stat().st_mtime_ns
        with Image.open(source) as image:
            assert image.size == (1536, 1536)
            inputs.append(np.asarray(image.convert('RGB')))
    out = np.empty((HEIGHT, WIDTH, 3), np.uint8)
    each = np.pi / 2
    half = np.tan(np.deg2rad(47.))
    lon = ((np.arange(WIDTH) + .5) / WIDTH - .5) * np.pi * 2
    for y in range(0, HEIGHT, 64):
        lat = (1. - (np.arange(y,y+64)[:,None]+.5)/HEIGHT) * each
        x = np.cos(lon) * np.cos(lat)
        r = np.sin(lon) * np.cos(lat)
        z = np.broadcast_to(np.sin(lat), x.shape)
        total = np.zeros_like(x)
        light = np.zeros((*x.shape,3))
        for rgb,(front,right,up) in zip(inputs, ((x,r,z),(r,-x,z),(-x,-r,z),(-r,x,z),(z,r,-x))):
            # Feather within the overscan only. Average in linear light.
            span = front * half
            use = span > np.maximum(np.abs(right),np.abs(up))
            u = right[use]/span[use]
            v = -up[use]/span[use]
            weight = np.minimum(1., (1.-np.maximum(np.abs(u),np.abs(v)))*13.)
            i,j = [np.clip((c+1.) * 768. - .5, 0., 1534.9999) for c in (u,v)]
            a,b = i.astype(int),j.astype(int)
            for da in (0,1):
                for db in (0,1):
                    alpha = (1.-np.abs(i-a-da))*(1.-np.abs(j-b-db))*weight
                    light[use] += (rgb[b+db,a+da]/255.)**2.2*alpha[:,None]
            total[use] += weight
        assert total.min() > .5
        out[y:y+64] = np.rint(255.*np.clip(light/total[...,None],0.,1.)**(1/2.2))
    Image.fromarray(out).save(ROOT / 'T_JianboDome.png')
    print('JIANBO_DOME_OK 4096x1024')


if __name__ == '__main__':
    bake()
