"""Independent game launches, fixed start cameras and mirrored keyboard paths."""
import argparse
from datetime import datetime
from pathlib import Path
import re

from check_playtest import require


def read_log(root, name, reflection=False):
    folder = root/name
    text = (folder/'log.txt').read_text(errors='replace')
    require('LoadMap(/Game/Maps/L_JinCi_Detail)' in text and 'LogExit: Exiting.' in text
            and not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                              r'JC_SAVE |JC_LOAD ', text), name+' interrupted or touched saves')
    old = name.startswith('Old') or 'Base' in name
    require(('-JinCiOldQiming' in text) == (old and not reflection) and
            ('-JinCiOldYingchu' in text) == (old if reflection else 'Keys' not in name) and
            ('-JinCiYingchuStudy' in text) == reflection and '-UserDir=' in text and
            '-benchmark' in text and '-fps=30' in text, name+' unexpected launch')
    return text


def keys(root):
    expected = []
    for name in ('OldKeys02', 'NewKeys02'):
        log = read_log(root,name)
        require('JC_QIMING_END runs=4' in log and '-nullrhi' in log and
                '-JinCiQimingStudy' in log and 'JC_QIMING frame=' not in log, name+' wrong mode')
        rows = re.findall(r'JC_QIMING_RUN run=(\d+) i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) '
                          r'yaw=([-.\d]+) floor=(\d) wet=([.\d]+) goal=\[([^\]]*)\]',log)
        require([(int(r[0]),int(r[1])) for r in rows] == [divmod(i,140) for i in range(560)],
                name+' incomplete route')
        path = [r[:8] for r in rows]
        if expected:
            require(path==expected,'movement or camera changed')
        expected = path
        for run,side in enumerate('ADDA'):
            data = rows[run*140:(run+1)*140]
            forward,bank = ('W','A') if run<2 else ('S','D')
            require(abs(float(data[10][3])-(530 if run%2==0 else -530))<.1 and
                    all(abs(float(r[5]))==(0 if run<2 else 180) and r[6]=='1' and float(r[7])==0
                        for r in data[6:]), name+' wet or off course')
            turn = '先对准门洞  ·  按 '+side+' 回到中间' if name.startswith('New') else '循青带出门，向左乘风'
            require(all(r[8]==turn for r in data[8:16]),name+' wrong side prompt')
            require(abs(float(data[46][3]))<5 and all(r[8]=='循青带  ·  按 '+forward+' 下阶'
                    for r in data[46:90]),name+' wrong descent')
            require(all(abs(float(r[4])-242.15)<.1 and -3370<float(r[2])<-3310
                    and '沿岸按 '+bank in r[8] for r in data[100:]),name+' missed landing')
            print(name,run,turn,forward,bank,'exit',data[-1][2:5])


def residency(log, name, court):
    records = re.findall(r'JC_YINGCHU frame=(\d+) hall=(-?\d+) spring=(-?\d+) shore=(-?\d+) contact=(-?\d+)',log)
    require([int(r[0]) for r in records]==[*range(1,25),60,125],name+' incomplete residency trace')
    calls = re.findall(r'JC_YINGCHU_START before=(\d+) after=(\d+) allowed=(\d+) bytes=(\d+) ms=([\d.]+)',log)
    fast = court and 'New' in name
    require(len(calls)<=int(fast), name+' unexpected startup wait')
    if calls:
        before, after, allowed, size, ms = calls[0]
        require(int(before)<int(after) and after==allowed and int(size)>0, name+' incomplete panorama')
    if court:
        require(all(tuple(map(int,r[1:]))==(13,11,12,12) for r in records[-2:]),name+' missing pond texture')
        if fast:
            require(all(int(r[1])==13 for r in records), name+' panorama streamed late')
    def time_at(marker):
        stamps = re.findall(r'^\[([\d.:-]+)\].*?'+re.escape(marker),log,re.M)
        require(len(stamps)==1, name+' missing or repeated '+marker)
        return datetime.strptime(stamps[0],'%Y.%m.%d-%H.%M.%S:%f')
    seconds = (time_at('JC_YINGCHU frame=1 ')-time_at('LogLoad: LoadMap: /Game/Maps/L_JinCi_Detail')).total_seconds()
    require(seconds>0,name+' invalid timestamps')
    print(name,'map to tick',seconds,'wait',calls,'first full hall',
          next((r[0] for r in records if r[1]=='13'),None),'mips',records[0],records[8],records[-1])


def views(root, reflection=False):
    import numpy as np
    from PIL import Image

    frames = (3,9,18,33,61,126)
    settled = {}
    for name in ('CourtBase01','CourtNew01','CourtNew02','CourtBase02','GateBase01','GateNew01'):
        log = read_log(root,name,reflection)
        court = name.startswith('Court')
        require(('-JinCiCourt' in log)==court and ('-JinCiBench' in log)==court and
                ('JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0' in log)==court and
                ('JC_APPROACH ready=1 visit=0' in log)!=court and
                '-JinCiChuguangProbe' in log and '-nullrhi' not in log, name+' wrong camera')
        calls = re.findall(r'JC_QIMING frame=(\d+) approach=(\d) resident=(\d+) queued=(\d+) ms=([.\d]+)', log)
        if court and (reflection or 'New' in name):
            require(len(calls)==1 and calls[0][0:2]==('0','0') and int(calls[0][2])==7 and
                    int(calls[0][3])<=7, name+' late warmup or missing surfaces')
        else:
            require(not calls,name+' unexpected court warmup')
        if reflection:
            residency(log,name,court)
        shots = re.findall(r'Tracing Screenshot "Frame(\d+)" taken with size: 1400 x 850',log)
        require(tuple(map(int,shots))==frames,name+' capture sequence')
        masks, ripples = [],[]
        for i in frames:
            p = root/name/'Saved/Screenshots/MacEditor'/f'Frame{i}.png'
            with Image.open(p) as image:
                require(image.size==(1400,850) and image.format=='PNG',name+' wrong file')
                image.verify()
            with Image.open(p) as image:
                rgb = np.asarray(image.convert('RGB'),dtype=np.int16)
            require(rgb.std()>10,name+' empty render')
            if court:
                # Use the same door pixels as the main proof. In the reflected
                # roof band record row contrast separately from the wood colour.
                masks.append(min(int((np.ptp(rgb[160:440,x:x+260],axis=2)>30).sum()) for x in (15,1110)))
                ripples.append(round(float(abs(np.diff(rgb[360:442,390:833],axis=0)).mean()),3))
            else:
                # The opening journey list sits on the left of this camera.
                masks.append(int((np.ptp(rgb[191:366,855:1300],axis=2)>40).sum()))
        require(masks[-1]>8000, name+' unsettled entry')
        print(name,'warm',calls,'colour',masks,'reflection',ripples)
        if name.startswith('CourtNew'):
            require(min(masks[2:])>8000, name+' late door colour')
            detail = ripples if reflection else ripples[2:]
            require(min(detail)>2.5, name+' late reflection detail')
        if name.startswith('GateNew'):
            require(min(masks[2:])>8000, name+' missing sign colour')
        if court in settled:
            error=float(abs(rgb-settled[court]).mean())
            print(name,'settled mean difference',round(error,3))
            require(error<6,name+' camera or settled appearance changed')
        else:
            settled[court]=rgb


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('mode',choices=('keys','views','reflection'))
    args = parser.parse_args()
    if args.mode=='keys':
        keys(args.root)
    else:
        views(args.root, args.mode=='reflection')
    print('PASS',args.mode)
