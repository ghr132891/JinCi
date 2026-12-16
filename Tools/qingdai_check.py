"""Match both gameplay views, the moving detail camera, and the lift prompt."""
from pathlib import Path
import re
import sys
import numpy as np
from PIL import Image
import check_playtest as qa

slopes='--cenglu' in sys.argv
series='Cenglu' if slopes else 'Qingdai'
base=Path(__file__).resolve().parents[1]/'Saved'/series
poses=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_QINGDAI_END frames=360' in log and 'LogExit: Exiting.' in log
    assert 'JC_READY 13 linked pieces' in log
    assert 'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log
    qa.inspect_grove(side,log)
    qa.inspect_outer_crowns(side,log,True,east=True)
    qa.inspect_fengsui(side,log)
    guide=slopes or side=='after'
    qa.inspect_qingdai(side,log,enabled=guide)
    qa.inspect_cenglu(side,log,enabled=slopes and side=='after')
    qa.inspect_range(side,log)
    qa.inspect_bank(log,huitan=True,split=True,xilan=True,chuiman=True,wangchi=True,qingwu=True)
    shots=re.findall(r'JC_QINGDAI_VIEW frame=(\d+) shot=(\d) eye=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) visible=(\d) lift=(\d) hint=([^\r\n]+)',log)
    assert len(shots)==270,(side,len(shots))
    for i,(frame,shot,x,y,z,visible,lift,hint) in enumerate(shots):
        assert int(frame)==i and int(shot)==i//90
        assert int(visible)==int(guide) and int(lift)==int(i>=180)
        assert hint==('从左侧青色风场上廊' if not guide else '循青带出门，向左乘风' if i<180 else '乘风登上南廊'),(i,hint)
        t=(i%90)/89
        t=t*t*(3-2*t)
        close=(-3450-1050*t,-2760,1930+310*t) if slopes else (-4230,-245-115*t,716-30*t)
        eye=((-4593.923,84,673.609),close,(-3277.779,-323.433,454.405))[i//90]
        assert all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),eye)),(side,i,x,y,z)
    flight=re.findall(r'JC_QINGDAI_FLIGHT frame=(\d+) key=(\d) gust=(\d) ground=(\d) pos=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+)',log)
    assert len(flight)==90 and all(int(row[0])==i for i,row in enumerate(flight))
    assert log.count('JC_FENGSUI_USE upper=0 seconds=2.25 signs=2')==1
    assert flight[0][2:4]==('0','1') and flight[1][1:3]==('1','1')
    assert all(row[2:4]==('1','0') for row in flight[3:59])
    assert all(row[2:4]==('0','1') for row in flight[-8:])
    x,y,z=map(float,flight[-1][4:])
    assert abs(x+3300)<120 and abs(y+3150)<140 and 940<z<1100,(x,y,z)
    print(side,'E flight landing',x,y,z)
    poses.append(([row[:5] for row in shots],flight))
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'{series}_{i:04d}',start,(1280,800)) for i in range(360)})==360
assert poses[0]==poses[1]


def read(side,i):
    with Image.open(base/side/f'{series}_{i:04d}.png') as im:
        return np.asarray(im.convert('L'),dtype=np.int16)


if slopes:
    # The old apron makes a flat ochre strip below the hill. Sample two
    # oblique views, away from the UI and most foreground branches.
    for i in (109,172):
        for side in ('before','after'):
            with Image.open(base/side/f'{series}_{i:04d}.png') as im:
                rgb=np.asarray(im.convert('RGB'),dtype=np.int16)
            foot=rgb[635:745,613:790]
            ochre=(foot[:,:,0]-foot[:,:,2]>26).mean()
            relief=rgb[400:466,614:780,1].std()
            print(side,i,'ochre fraction, green channel deviation',ochre,relief)
            if side=='after':
                assert ochre<.05 and relief>7
            else:
                assert ochre>.20 and relief<6
    for j,name in enumerate(('door','ridge','lift','flight')):
        samples=[]
        for i in range(90*j,90*j+90):
            d=abs(read('after',i)-read('before',i))
            # The moving actor overlaps the platform. Track the silhouette
            # separately during landing; keep checking the whole path above.
            platform=np.concatenate((d[400:740,260:412],d[400:740,580:880]),axis=1)
            samples.append([(d>=10).mean(),(d[128:274,:245]>=10).mean(),
                            (platform>=10).mean(),(d[400:740,412:580]>=10).mean()])
        a=np.array(samples)
        print(name,'whole, upper left, platform, actor',a.mean(axis=0),'peak',a.max(axis=0))
        if j==0: assert a[:,0].max()<.03
        if j==1: assert a[:,0].mean()>.05
        if j==3:
            assert a[38,1]>.10 and a[24:59,1].mean()>.07
            assert a[:,2].max()<.003
            assert a[:,3].mean()<.02 and a[:,3].max()<.16
    sys.exit(0)

for j,name in enumerate(('door','silk','lift')):
    values=[]
    for i in range(90*j,90*j+90):
        d=abs(read('after',i)-read('before',i))
        values.append([d.mean(),(d>=10).mean(),(d[135:385,:300]>=10).sum(),
                       (d[140:470,340:810]>=10).sum(),(d[155:385,:12]>=10).sum()])
    a=np.array(values)
    print(name,'mean, fraction >=10, guide pixels, hall pixels, left edge pixels',a.mean(axis=0),'peak',a.max(axis=0))
    if j==0:
        assert a[:,2].min()>6000 and a[:,3].max()<150 and a[:,1].max()<.05
        assert a[:,4].max()<8, 'ribbon tails clipped along the left side of the doorway view'
    if j==1: assert .03<a[:,1].mean()<.70
    if j==2: assert a[:,1].max()<.01
for side in ('before','after'):
    region=np.stack([read(side,i)[155:385,:282] for i in range(90)])
    change=(abs(region[:-15]-region[15:])>=10).mean()
    print(side,'motion fraction over half a second',change)
    assert change>.015 if side=='after' else change<.002
