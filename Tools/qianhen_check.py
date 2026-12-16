"""Measure paired UE captures at the stair roots, clear runnel and high tide."""
from pathlib import Path
import numpy as np
from PIL import Image

base=Path(__file__).resolve().parents[1]/'Saved/Qianhen'


def read(side,i):
    with Image.open(base/side/f'Qianhen_{i:04d}.png') as image:
        assert image.size==(1280,800)
        return np.asarray(image.convert('L'),dtype=np.int16)


def measure():
    shots={'player':[], 'roots':[], 'runnel':[], 'arch':[], 'covered':[], 'release':[], 'drained':[]}
    def sample(key,d):
        shots[key].append((d.mean(),abs(d).mean(),(d<=-10).mean(),(d>=10).mean()))
    for i in range(270):
        delta=read('after',i)-read('before',i)
        if i<90:
            sample('player',delta)
        elif i<180:
            sample('roots',delta[462:628,295:1030])
            sample('runnel',delta[675:786,50:492])
            sample('arch',delta[24:258,324:1098])
        elif i<205:
            sample('covered',delta)
        elif i<250:
            sample('release',delta)
        else:
            sample('drained',delta)
    for key,values in shots.items():
        a=np.array(values)
        print(key,len(a),'signed, absolute, darker, lighter',a.mean(axis=0).round(6),
              'peak abs mean',round(a[:,1].max(),4))
    return {key:np.array(values) for key,values in shots.items()}


if __name__=='__main__':
    values=measure()
    assert values['arch'][:,1].max()<1 and values['covered'][:,1].max()<1
    assert values['release'][:,1].max()<6
    assert values['release'][-5:,0].mean()<values['release'][:5,0].mean()-.5
    assert values['player'][:,1].max()<4 and values['drained'][:,1].max()<6
    assert values['roots'][:,0].max()<-.4 and values['runnel'][:,1].max()<4
