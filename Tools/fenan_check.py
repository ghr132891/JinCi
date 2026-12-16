"""Measure paired images and the transition through the entire drain."""
from itertools import product
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

base=Path(__file__).resolve().parents[1]/'Saved/Fenan'


def read(side,i):
    with Image.open(base/side/f'Fenan_{i:04d}.png') as image:
        assert image.size==(1280,800)
        return np.asarray(image.convert('L'),dtype=np.int16)


def estimate(eye,target,fov,parts):
    # Conservative 16:9 view test only. No occlusion or shadow-pass assumptions.
    forward=np.subtract(target,eye)
    forward=forward/np.linalg.norm(forward)
    right=np.cross((0,0,1),forward)
    right/=np.linalg.norm(right)
    up=np.cross(forward,right)
    slope=math.tan(math.radians(fov/2))
    planes=(forward*slope+right,forward*slope-right,
            forward*slope*9/16+up,forward*slope*9/16-up)
    kept=[]
    for key,item in parts.items():
        low,high=np.array(item['bounds'])
        centre=(low+high)/2
        corners=np.array(list(product(*zip(low,high))))
        points=(corners-centre)*1.005+centre-eye
        if all(np.max(points@plane)>=0 for plane in planes):
            kept.append(key)
    print('bounds',eye,kept,sum(parts[k]['triangles'] for k in kept))


manifest=base/'mesh/parts.json'
if manifest.is_file():
    parts=json.loads(manifest.read_text())
    assert len(parts)==8 and sum(item['triangles'] for item in parts.values())==214940
    estimate((1925,-1792,-650),(1713,-1582,-671),60,parts)
    estimate((-2370,-2625,213.5),(-2046,-2950,171),56,parts)


for shot,label in enumerate(('player','steps','shore')):
    stats=[]
    for i in range(90*shot,90*(shot+1)):
        delta=abs(read('after',i)-read('before',i))
        stats.append((delta.mean(),(delta>=10).mean(),(delta>=40).mean()))
    a=np.array(stats)
    print(label,'frames',len(stats),'mean, fraction >=10, fraction >=40',
          a.mean(axis=0).round(7),'peak',a.max(axis=0).round(7),'worst frame',shot*90+a[:,0].argmax())
    assert a[:,0].max()<1 and a[:,1].max()<.015 and a[:,2].max()<.003,label
