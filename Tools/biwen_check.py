"""Compare wet and exposed returns and verify the camera-relative retreat keys."""
import argparse
from pathlib import Path
import re

import numpy as np

import shouyan_check as stone
from check_playtest import require
from yuyin_check import read_capture_file


def edition(log,old):
    stone.edition(log,False)
    require('-JinCiBiwenStudy' in log and ('-JinCiOldBiwen' in log)==old,'return water variant')
    require(re.findall(r'JC_BIWEN pair=(\d+)',log)==([] if old else ['1']),'pool/wake pair')
    require(log.count('JC_ANBO pair=1')==1,'bank water')


def surface(log,old):
    edition(log,old)
    stone.ground.surface(log,False)


def keys(base):
    landing=stone.ground.post.water.landing
    landing.socket.keys(base,check_wall=surface,
        check_bank=lambda log,old:landing.route(log,False),old_socket=False)


def edges(log,old):
    rows=re.findall(r'JC_BIWEN_WALK step=(\d+) x=(\S+) y=(\S+) z=(\S+) yaw=(\S+) '
                    r'warn=(\d) wet=(\S+) floor=(\d) gust=(\d) wave=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(280)),'stair approaches')
    goals=re.findall(r'JC_BIWEN_WALK step=\d+ [^\n]+ goal=\[(.*?)\]',log)
    require(len(goals)==280,'route objective samples')
    data=np.asarray([r[1:-1] for r in rows],float)
    for i,key in enumerate(('A','D')):
        n=i*140
        x,y,z,yaw,warn,wet,floor,gust,wave=data[n:n+140].T
        hint=[r[-1] for r in rows[n:n+140]]
        print('edge',i,x[0],x[46],x[-1],hint[46],hint[67],hint[89],hint[128])
        require(not gust.any() and not wet.any() and floor[6:].all() and np.ptp(y)<.15 and
                abs(y[46]-(2*i-1)*560.)<.15 and -3120.<x[46]<-3000. and x[-1]<-3400. and
                np.ptp(x[50:90])<.1 and warn[46:90].all() and not warn[-1],'bank movement')
        require(yaw[46]==0. and yaw[89]==(2*i-1)*90. and np.max(abs(np.diff(yaw)))<=3.,
                'camera quarter turn')
        require(wave[46] and not wave[110:].any(),'missing or persistent ripple')
        if not old:
            safe='先退回石道，再沿岸找风盘'
            require(all(v==safe for v in goals[n+46:n+105]) and
                    all(v!=safe for v in goals[n+109:n+140]),'route key conflict or stale goal')
            print('objective',goals[n+89],goals[n+112])
            diagonal='S+'+key
            for start,end,expected in ((46,53,'S'),(62,73,diagonal),(84,92,key)):
                require(all('按 '+expected+' 远离水边' in v for v in hint[start:end]),
                        'retreat key '+expected)
            side='右侧深水' if i==0 else '左侧深水'
            require(all(v.startswith(side) and '远离水边' not in v for v in hint[96:105]) and
                    not any(hint[108:]),'retreat facing or stale warning')
    return data


def compare(base,*,check=edition,old_guide=True):
    paths=[]
    def capture(log,old):
        check(log,old)
        paths.append(edges(log,old and old_guide))
        tide=r' step=(\d+) tide=(\S+) phase=(\d+)'
        north=re.findall('JC_BIWEN_DRAIN'+tide,log)
        require(len(north)==150 and north==re.findall('JC_ANBO_DRAIN'+tide,log),
                'north stair water level or timing')
    names=stone.compare(base,check=capture,old_guide=False)
    require(np.allclose(*paths,atol=.06,rtol=0),'walk, warning or camera drift')
    names+=[f'Biwen_{n+t:03}' for n in (0,140) for t in (30,46,67,89,99,112)]
    names+=[f'Biwen_{n:03}' for n in (309,324,425)]
    return names


def passage(base):
    for name,mask in stone.ground.post.water.named_pairs(base,compare(base)):
        scene=int(mask[115:730,20:1260].sum())
        print(name,int(mask.sum()),scene)
        if name in ('Shouyan_226','Shouyan_244','Biwen_309','Biwen_324'):
            require(scene>1000 and mask[0:210].sum()<200,'reflection missing or outside water '+name)
        if name in ('Biwen_425','Shouyan_297','Shouyan_341','Apron_309','Shouyan_177','Jiye_205'):
            require(scene<400,'unrelated dry area '+name)


def profile(base,*,check=edition):
    stone.ground.post.profile(base,check=check,compare_turn=False)
    # Separate a slow frame on a cut from continuous movement. Preserve
    # launch order to compare default and reversed timing runs.
    def started(directory):
        # A background process can append shutdown messages after the next
        # game exits. Use the in-game timestamp, not the file modification time.
        log=directory.with_suffix('.log').read_text(errors='replace')
        stamp=re.search(r'^\[([0-9.:-]+)\][^\n]*JC_GUITING cast=',log,re.M)
        require(stamp is not None,'missing courtyard start '+directory.name)
        return stamp[1]

    for directory in sorted((base/n for n in ('Base01','New02','New03','Base04')),key=started):
        capture,=(directory/'Saved/Profiling/CSV').glob('Profile*.csv')
        fields,rows=read_capture_file(capture,480)
        keys=('FrameTime','GPUTime','RenderThreadTime','GameThreadTime',
              'Exclusive/RenderThread/RDG_Execute','Exclusive/GameThread/EventWait')
        # Counters beyond the first four can be absent on other RHIs.
        cols={k:fields.index(k) for k in keys if k in fields}
        a=max(range(69,128),key=lambda i:float(rows[i][cols['FrameTime']]))
        print('approach peak',directory.name,a,
              ' '.join(f'{k}={float(rows[a][j] or 0):.2f}' for k,j in cols.items()))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','landing','profile'))
    args=parser.parse_args()
    if args.mode=='profile':
        profile(args.base)
    else:
        {'keys':keys,'landing':passage}[args.mode](args.base)
    print('PASS',args.mode)
