"""Verify painted beams at both entrances and compare the Mac player views."""
import argparse
from pathlib import Path
import re
from yunbian_check import FRAMES, VIEWS, require, verify_log

SHOTS=VIEWS+('Upper','Paint','Return','GatePaint')
AT=FRAMES+(429,474,519,564)
WINDOWS={
    'Avenue':(320,122,760,24),
    'Paint':(100,410,1260,77),
    'GatePaint':(68,392,1220,70),
    'Return':(340,502,850,55),
    'WaterStage':(30,257,476,15),
    'Mountain':(74,142,343,26),
}


def beams(log,active):
    lines=re.findall(r'JC_CAIFANG x=([^\r\n]+)',log)
    if not active:
        require(not lines,'comparison already has new beams')
        return
    require(len(lines)==2,'expected two beam groups')
    for line,(x,n,count) in zip(lines,[(-29300,4,212),(-18800,5,319)]):
        match=re.fullmatch(fr'{x} beams={n} flowers={count} faces=(\d+) invalid=0 '
                           r'material=M_Scroll collision=0 shadow=1',line)
        require(match and 124*n<=int(match[1])<5000,'invalid fascia '+line)


def study(base):
    from PIL import Image
    import numpy as np

    def load(side):
        log=(base/(side+'.log')).read_text(errors='replace')
        beams(log,side=='after')
        return verify_log(log,True,views=SHOTS,frames=AT,stamp='JC_CAIFANG_END frames=12')

    old,eyes=load('before')
    new,now=load('after')
    require(old-new==9 and eyes==now,'wrong beam replacements or unmatched cameras')
    print(f'walk instances {old} -> {new}, supports 136')
    for name in SHOTS:
        def view(side):
            with Image.open(base/side/'Saved/Screenshots/MacEditor'/('Board'+name+'.png')) as img:
                require(img.size==(1400,850),'wrong image size')
                return np.asarray(img.convert('RGB'),dtype=np.float32)

        a,b=view('before'),view('after')
        diff=np.abs(a-b)
        print(f'{name} full MAE={diff.mean():.4f}')
        if name in ('WaterStage','Mountain'):
            lower=diff[360:].mean()
            require(lower<2,'unexpected change below the frieze')
            print(f'  lower MAE={lower:.4f}')
        if name not in WINDOWS:
            continue
        x,y,w,h=WINDOWS[name]
        def window(image):
            return image[y:y+h,x:x+w]
        def gradients(image):
            return [np.abs(np.diff(window(image),axis=i)).mean() for i in (1,0)]
        left,top=gradients(a)
        right,bottom=gradients(b)
        print(f'  dx={left:.2f}->{right:.2f} dy={top:.2f}->{bottom:.2f}')
        require(window(diff).mean()>5 and right>left*1.4,'no horizontal detail in '+name)
        if name=='Avenue':
            # Check floral pitch independently of brightness and local weathering.
            field=window(b).mean(axis=2)
            field-=field.mean(axis=1,keepdims=True)
            def similarity(k):
                p,q=field[:,k:],field[:,:-k]
                return (p*q).sum()/max(1.,np.linalg.norm(p)*np.linalg.norm(q))
            pitch=max(range(28,41),key=similarity)
            print(f'  pitch={pitch} correlation={similarity(pitch):.3f}')
            require(33<=pitch<=35 and similarity(pitch)>.50,'incorrect upper beam spacing')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    study(parser.parse_args().directory)
