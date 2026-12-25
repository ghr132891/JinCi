"""Verify the offering hall shoulder view and preserve keyboard and drain routes."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

import anbo_check as water
from check_playtest import require
from yuyin_check import read_capture_file


def edition(log,old):
    require('-JinCiBizhuStudy' in log and ('-JinCiOldBizhu' in log)==old,'post variant')


def surface(log,old):
    edition(log,old)
    water.surface(log,False)


def keys(base):
    water.landing.socket.keys(base,check_wall=surface,
        check_bank=lambda log,old:water.landing.route(log,False),old_socket=False)


def turn(log,old):
    edition(log,old)
    water.drain(log,False)
    require(log.count('JC_BIZHU_POST mesh=SM_XianDian_Screen hit=')==1,'offering post collision')
    rows=re.findall(r'JC_BIZHU step=(\d+) enabled=(\d) x=(\S+) y=(\S+) z=(\S+) yaw=(\S+) pitch=(\S+)',log)
    require(len(rows)==140,'turn samples')
    data=np.asarray(rows,dtype=float)
    require(np.array_equal(data[:,0],np.arange(140)) and (data[:,1]==int(not old)).all(),'turn order')
    return data[10:,2:]


def passage(base):
    eyes=[]
    def capture(log,old):
        eyes.append(turn(log,old))
    names=water.compare_routes(base,capture)
    names+=['Anbo_064','Anbo_117','EbbStone_029','EbbStone_040','EbbStone_051','EbbStone_145']
    names+=[f'Bizhu_{step:03}' for step in (60,70,80,112)]
    require(np.array_equal(eyes[0][:,3:],eyes[1][:,3:]) and
            np.allclose(eyes[1][:,4],-26.,atol=.01),'pitch or heading drift')
    jump=[np.linalg.norm(np.diff(view[:,:3],axis=0),axis=1) for view in eyes]
    print('turn peak',*(round(float(v.max()),2) for v in jump))
    require(jump[1].max()<20 and jump[1].max()<jump[0].max()*.6,'turn discontinuity')
    require(np.allclose(eyes[0][[0,-1]],eyes[1][[0,-1]],atol=.1),'camera outside turn')
    for name,mask in water.named_pairs(base,names):
        scene=int(mask[130:720,40:1240].sum())
        print(name,int(mask.sum()),scene)
        if name in ('Socket_069','Bizhu_070'):
            require(scene>150000,'missing retraction')
            # Translucent HUD backing changes with the water behind it.
            # Compare the bright glyphs independently of the visible scenery.
            text=[]
            light=[]
            for part in ('before','after'):
                with Image.open(base/part/'keys/Saved/Guiting'/(name+'.png')) as im:
                    values=np.asarray(im.convert('L'))
                text.append(values[60:86,910:1240]>133)
                light.append(values[135:419,1010:1250].mean())
            overlap=np.count_nonzero(text[0]&text[1])/max(1,np.count_nonzero(text[0]|text[1]))
            print('post',name,np.round(light,1),round(overlap,3))
            require(light[1]>light[0]+35 and overlap>.9,'post or guidance')
        if name.startswith(('EbbStone_','Anbo_','Nanxi_','Apron_','Bend_')):
            require(scene<300,'camera outside the corner '+name)


def profile(base,*,check=edition,compare_turn=True):
    reference=None
    for name in ('Base01','New02','New03','Base04'):
        log=(base/(name+'.log')).read_text(errors='replace')
        check(log,name.startswith('Base'))
        water.check_pair(log,False)
        water.landing.socket.edition(log,False)
        require('-JinCiFengzuoProfile' in log and 'Tracing Screenshot' not in log and
                'JC_GUITING_END steps=2340' in log and 'LogExit: Exiting.' in log,'profile completion')
        route=water.landing.socket.route(log,False)
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1,'profile CSV')
        fields,rows=read_capture_file(files[0],480)
        indices=[fields.index(k) for k in ('FrameTime','GPUTime','View/PosX','View/PosY','View/PosZ')]
        frames=np.asarray([[float(row[k]) for k in indices] for row in rows])
        require(np.isfinite(frames).all() and frames[16:477,:2].min()>0,'invalid timing')
        if reference is None:
            reference=route,frames
        require(np.allclose(reference[0],route,rtol=0,atol=.06),'side approach drift')
        offset=np.linalg.norm(frames[:,2:]-reference[1][:,2:],axis=1)
        print(name,'view',offset[70:74].round(2))
        require(offset[16:60].max()<.25 and offset[80:477].max()<.25,
                'unexpected framing on the other approach or flight')
        if compare_turn and name.startswith('New'):
            require((offset[69:75]>100.).all() and (offset[69:75]<150.).all(),
                    'post not cleared in play')
        else:
            require(offset[60:80].max()<.25,'baseline drift')
        for key,start,end in [('side',69,128),('slow',279,338),('flight',129,249),('return',339,459)]:
            t,g=frames[start:end,:2].T
            print('run',name,key,len(t),*np.round([np.median(t),np.percentile(t,95),max(t),
                                                   np.percentile(g,95)],2),int((t>80).sum()))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','landing','profile'))
    args=parser.parse_args()
    {'keys':keys,'landing':passage,'profile':profile}[args.mode](args.base)
    print('PASS',args.mode)
