"""Check matched south court weathering, cup directions and return through the arch."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_tongxiu, inspect_taimu, inspect_guihuan, inspect_mendao, inspect_mencai, inspect_dengsha, require
from chiwen_check import view
from quanan_check import replay
from qupan_check import route
from chixi_check import replay as crossing
from yuyin_check import read_capture_file
from taimu_check import verify_meshes


def cups(base, views):
    reference = None
    for name in (('before','after') if views else ('before','after','mirror','turn','tap')):
        data, log = replay(base, name, tongxiu=True)
        inspect_taimu(name, log)
        inspect_tongxiu(name, log, active=name!='before')
        goals = re.findall(r'JC_QUANAN_RUN i=\d+ [^\r\n]*?goal=\[([^\]]*)\]', log)
        require('-JinCiTongxiuLook' in log and len(goals)==400, 'cup route')
        expected = list(range(40,50)) if name not in ('turn','before') else []
        direction = '向右转看双杯' if name=='mirror' else '向左转看双杯'
        require([i for i,g in enumerate(goals) if '转看双杯' in g]==expected and
                all(direction in goals[i] for i in expected) and
                '泉流何时停止' in goals[50] and abs(data[50,5]+90.)<.1, 'direction or stale hint')
        if name=='before':
            reference = data[:,1:]
        if name=='after':
            require(np.allclose(data[:,1:], reference, atol=.1, rtol=0), 'different movement or amounts')
    if views:
        for i in (30,44,58,95,189,253,389):
            a,b = [view(base/n/'Saved/Guanquan'/f'Walk_{i:04d}.png') for n in ('before','after')]
            delta = abs(a-b).mean(axis=2)
            require(min(a.std(), b.std())>12 and delta[175:560,60:840].mean()<2., 'cups or water moved')
            if i==44:
                require((delta[50:96,910:1248]>16).sum()>200, 'direction not visible')
            print('cups', i, 'scene mean', round(delta[175:560,60:840].mean(),3))


def canal(base):
    ref = None
    for name in ('prior','current'):
        verify_meshes(base, name, True)
        for phase in ('Write','Resume'):
            inspect_tongxiu(name,(base/f'{name}-{phase}.log').read_text(errors='replace'),active=name=='current')
        data,_ = route(base,name,inherited=True)
        require(ref is None or np.allclose(data,ref,atol=.25,rtol=0), 'position changed')
        ref = data
    walk = [10,60,120,180,230,280,340,366,380,398,420,583,924,1308]
    for shot in [f'Canal_{i:03d}' for i in walk]+[f'Yard_{i}' for i in range(4)]:
        a,b = [view(base/n/'Saved/Screenshots/MacEditor'/(shot+'.png')) for n in ('prior','current')]
        delta = abs(a[128:675]-b[128:675]).mean(axis=2)
        require(min(a.std(),b.std())>12, 'empty picture')
        if shot.startswith('Canal'):
            require(delta.mean()<3 and (delta>12).mean()<.04, 'main route changed')
        else:
            threshold = {'Yard_0':12000, 'Yard_1':500, 'Yard_2':9000, 'Yard_3':900}
            require((delta>12).sum()>threshold[shot], 'weathering missing '+shot)
            if shot=='Yard_0':
                require(delta[:,340:970].mean()<1., 'passage occluded')
            if shot=='Yard_2':
                for row in (335,418,502):
                    require(abs(a[row:row+8,470:810]-b[row:row+8,470:810]).mean()<1., 'ruler changed')
            print(shot, 'mean change',round(delta.mean(),3), 'over 12 pixels', (delta>12).sum())


def pools(base, timed, *, tingyu=False, xingwan=False, xinggen=False, mendao=False, mencai=False, dengsha=False):
    reference = None
    mencai = mencai or dengsha
    mendao = mendao or mencai
    xinggen = xinggen or mendao
    xingwan = xingwan or xinggen
    names = ('Base01','New02','New03','Base04') if timed else ('before','after','skip')
    for name in names:
        active = name in ('after','skip','New02','New03')
        data, log = crossing(base,name,tongxiu=True,tingyu=xingwan or (tingyu and active),
                             xingwan=xinggen or (xingwan and active),xinggen=mendao or (xinggen and active))
        if mencai:
            require('-JinCiMencaiStudy' in log, 'missing gate beam study')
            inspect_guihuan(name,log)
            inspect_mendao(name,log)
            inspect_mencai(name,log,active=dengsha or active)
            if dengsha:
                require('-JinCiDengshaStudy' in log, 'missing silk study')
                inspect_dengsha(name,log,active=active)
        elif mendao:
            require('-JinCiMendaoStudy' in log and '-JinCiOldXinggen' not in log, 'gate version')
            inspect_guihuan(name,log)
            inspect_mendao(name,log,active=active)
        elif xinggen:
            require('-JinCiXinggenStudy' in log and ('-JinCiOldXinggen' in log)!=active and
                    '-JinCiOldXingwan' not in log, 'root version')
        elif xingwan:
            require('-JinCiXingwanStudy' in log and ('-JinCiOldXingwan' in log)!=active, 'tree version')
        if tingyu:
            require(('-JinCiOldTingyu' in log) != active, 'incorrect shallow bank version')
        inspect_taimu(name,log)
        inspect_tongxiu(name,log,active=xingwan or tingyu or active)
        require('-JinCiTongxiuPools' in log, 'wrong court')
        # Skip omits E. The walk and collision checks must still agree.
        pose = data[:,1:7]
        if timed:
            require('-csvGpuStats' in log and 'Tracing Screenshot' not in log, 'invalid capture')
            stamps = re.findall(r'JC_TONGXIU_CLOCK i=(\d+) game_frame=(\d+)',log)
            require([(int(i),int(n)) for i,n in stamps]==[(i,i+31) for i in range(740)], 'game frame mismatch')
            paths = list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
            require(len(paths)==1 and paths[0].name in log, 'missing profile')
            cols, rows = read_capture_file(paths[0], 800)
            keys = ('FrameTime','GPUTime','View/PosX','View/PosY','View/PosZ')
            values = np.array([[float(r[cols.index(k)]) for k in keys] for r in rows[31:771]])
            require(np.isfinite(values).all() and values[:,:2].min()>0., 'bad performance sample')
            pose = np.hstack((pose,values[:,2:]))
            sections = [('ponds',100,300),('arch',300,383),('walk',10,646)]
            if xingwan:
                sections.extend([('turn',405,450),('gate',450,590)])
            if xinggen:
                # Keep the three counters separate. GPU timings can overlap.
                for key in ('GPU/Basepass','GPU/ShadowDepths','GPU/Prepass'):
                    if key in cols:
                        samples = np.array([float(row[cols.index(key)]) for row in rows[31:771]])
                        print(name,key,'arch/turn/gate median',
                              [round(float(np.median(samples[a:b])),2) for a,b in
                               ((300,383),(405,450),(450,590))])
            for zone,a,b in sections:
                print(name,zone,'frame/GPU median and p95',np.percentile(values[a:b,:2],[50,95],axis=0).T.round(2).tolist())
        require(reference is None or np.allclose(reference,pose,atol=.25,rtol=0), 'movement or camera changed')
        reference = pose
    if timed or xingwan:
        return
    for i in (38,96,150,215,259,280,302,319,332,346,362,380,430,590):
        a,b = [view(base/n/'Saved/Chixi'/f'Walk_{i:04d}.png') for n in ('before','after')]
        delta = abs(a[128:675]-b[128:675]).mean(axis=2)
        require(min(a.std(),b.std())>12 and delta.mean()<8, 'walk image drift')
        changed = (delta>12).sum()
        if tingyu and i in (319,332,346,362):
            require(1500<changed<15000 and (delta[:,810:]>12).sum()<250 and
                    (abs(a[50:95,905:1220]-b[50:95,905:1220]).mean(axis=2)>12).sum()>500,
                    'bank missing, unrelated changes or stale direction')
            if i==346:
                require((delta[236:402,:444]>12).sum()>3800, 'missing shallows below the arch')
        if not tingyu and i in (319,332,346,362):
            require(changed>4500, 'arch unchanged during approach')
        if i in (430,590):
            require(changed<500, 'unexpected change beyond the gate')
        print('pass', i, 'pixels over 12', changed)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','canal','pools','timing'))
    args = parser.parse_args()
    if args.mode in ('pools','timing'):
        pools(args.base,args.mode=='timing')
    elif args.mode=='canal':
        canal(args.base)
    else:
        cups(args.base,args.mode=='views')
    print('PASS',args.mode)
