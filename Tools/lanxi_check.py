"""Cap stone vegetation and the playable west stair in both pond states."""
import argparse
from pathlib import Path

import numpy as np

from nanjian_check import named_pairs
from check_playtest import inspect_cap_grass,require
from yuyin_check import read_capture_file
import xiguang_check as landing


def surface(log,old):
    landing.surface(log,False)
    inspect_cap_grass(log,old)


def profile(log,old):
    landing.profile(log,False)
    inspect_cap_grass(log,old)


def transitions(base):
    # The captured view can lag the control step. Anchor the windows
    # on the eye position in the CSV, independent of the scripted reset.
    fields=('View/PosX','View/PosY','View/PosZ','FrameTime','GPUTime','RenderThreadTime',
            'Exclusive/RenderThread/RenderShadows','Exclusive/RenderThread/EventWait/Visibility')
    for name in ('Base01','New02','New03','Base04'):
        csv,=(base/name/'Saved/Profiling/CSV').glob('Profile*.csv')
        columns,rows=read_capture_file(csv,720)
        indices=[columns.index(field) for field in fields]
        data=np.asarray([[float(row[i]) for i in indices] for row in rows])
        require(np.isfinite(data).all(),'nonfinite timing')
        moves=np.linalg.norm(np.diff(data[:,:3],axis=0),axis=1)
        for step in (120,270,420,570):
            cuts=np.flatnonzero(moves[step-4:step+6]>4000)+step-3
            require(len(cuts)==1,'missing west camera cut')
            cut=int(cuts[0])
            for side,start in (('before',cut-5),('after',cut)):
                i=start+int(np.argmax(data[start:start+5,3]))
                print('reset',name,step,cut,side,i,*np.round(data[i,3:],3))


def keys(base):
    landing.socket.keys(base,check_wall=surface,check_bank=lambda log,old:landing.route(log,False),
                        old_socket=False)


def views(base):
    keys(base)
    extras=landing.socket.EXTRA+landing.BEND+landing.APRON
    inspect_images(landing.west.pairs(base,extra=extras))


def landing_only(base):
    paths=[]
    for part in ('before','after'):
        log=(base/part/'keys.log').read_text(errors='replace')
        require('-JinCiLanxiLanding' in log and 'JC_GUITING_END steps=2340' in log and
                'LogExit: Exiting.' in log and 'JC_FAIL' not in log,'short replay completion')
        require(log.count('JC_LANXI_WARM held=150')==1,'missing court warmup')
        landing.edition(log,False)
        inspect_cap_grass(log,part=='before')
        paths.append(landing.route(log,False,landing_only=True))
    require(paths[0].shape==(395,7) and np.allclose(*paths,rtol=0,atol=.06),'landing drift')
    inspect_images(named_pairs(base,landing.BEND+landing.APRON))


def inspect_images(pairs):
    for name,mask in pairs:
        cue=int(mask[55:120,890:1255].sum())
        cap=int(mask[418:666,690:835].sum())
        print(name,int(mask.sum()),cap,cue)
        if name in landing.BEND:
            require(mask.sum()<18000,'unstable court materials at '+name)
        if name=='Apron_257':
            require(cap>450,'unchanged cap')
        if name in landing.APRON:
            require(cue<80,'changed bridge directions at '+name)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','landing','profile'))
    args=parser.parse_args()
    if args.mode=='profile':
        landing.west.measure(args.base,check_wall=profile,
                             check_route=lambda log,old:landing.fern.bank(log,False))
        transitions(args.base)
    else:
        {'keys':keys,'views':views,'landing':landing_only}[args.mode](args.base)
    print('PASS',args.mode)
