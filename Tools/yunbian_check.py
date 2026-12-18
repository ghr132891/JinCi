"""Check entrance board installation and compare same-view Mac captures."""
from pathlib import Path
import argparse
import re

VIEWS=('Mountain','WaterStage','Gate','GateSide','Rail','Avenue','Stage','StageSide')
FRAMES=(54,114,159,204,249,294,339,384)
BOARDS=('Gate x=-29702 z=519','Stage x=-19370 z=587')


def require(ok,message):
    if not ok:
        raise ValueError(message)


def verify_log(log,active,*,views=VIEWS,frames=FRAMES,stamp='JC_YUNBIAN_END frames=8'):
    require('LogExit: Exiting.' in log and not re.search(
        r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',log),
        'incomplete or failed capture')
    boards=re.findall(r'JC_YUNBIAN mesh=SM_Yunbian([^\r\n]+)',log)
    expected=[name+' slots=2 collision=0 shadow=1' for name in BOARDS] if active else []
    require(boards==expected,'wrong boards, placement, materials, shadows or collision')
    pieces=re.findall(r'JC_TEMPLE_WALK pieces=(\d+) supports=136 ready=1',log)
    require(len(pieces)==1,'check walk supports')
    require('JC_GARDEN_ZONE zone=walk batches=40 triangles=1986130 ready=1' in log,
            'unexpected approach vegetation')
    require('JC_WENJIN part=rim count=2 material=M_WenjinBrass collision=0' in log and
            'JC_WENJIN part=tablet count=1 material=M_WenjinStone collision=0' in log,
            'pool rim or tablet changed')
    shots=re.findall(r'JC_YUNBIAN_VIEW shot=(\w+) frame=(\d+)',log)
    require(shots==list(zip(views,map(str,frames))) and stamp in log,
            'missing or mistimed shots')
    cameras=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    require(len(set(cameras))==len(cameras)==len(views)-2,'missing or repeated fixed views')
    return int(pieces[0]),cameras


def check(base):
    from PIL import Image
    import numpy as np
    def load(side):
        return verify_log((base/(side+'.log')).read_text(errors='replace'),side=='after')
    old,eyes=load('before')
    new,now=load('after')
    require(old-new==74 and eyes==now,'instance delta or cameras changed')
    print(f'walk instances {old} -> {new}, supports 136')
    for shot in VIEWS:
        def view(side):
            path=base/side/'Saved/Screenshots/MacEditor'/('Board'+shot+'.png')
            with Image.open(path) as img:
                require(img.size==(1400,850),'unexpected resolution')
                return np.asarray(img.convert('RGB'),dtype=np.float32)
        a,b=view('before'),view('after')
        delta=np.abs(b-a)
        require(delta.mean()>.04,shot+' unchanged')
        print(f'{shot} full MAE={delta.mean():.4f}')
        if shot=='Avenue':
            # Record the old stretched scrollwork separately from the board.
            for label,image in (('before',a),('after',b)):
                beam=image[122:146,320:1080]
                dx,dy=(np.abs(np.diff(beam,axis=k)).mean() for k in (1,0))
                print(f'  {label} upper beam dx={dx:.2f} dy={dy:.2f}')
        if shot in ('Mountain','WaterStage'):
            gate=shot=='Mountain'
            x,y,w,h=(435,56,408,132) if gate else (516,194,284,95)
            panel=delta[y:y+h,x:x+w]
            require(panel.mean()>9,'missing replacement in player view')
            lower=delta[360:]
            require(lower.mean()<2,'unexpected change in lower player view')
            print(f'  board MAE={panel.mean():.3f} lower MAE={lower.mean():.4f}')
            for centre in ([578,700] if gate else [588,658,728]):
                top,bottom=(82,162) if gate else (214,266)
                crop=b[top:bottom,centre-26:centre+26].mean(2)
                span=np.percentile(crop,95)-np.percentile(crop,25)
                require(span>65,'low character contrast')
                print(f'  x={centre} contrast={span:.2f}')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('base',type=Path)
    check(cli.parse_args().base)
