"""Check the direct and alternate routes through the south, north and west knot stations."""
import argparse
import re
from pathlib import Path

from check_playtest import inspect_loft, require, XIANYIN


def verify_north(text, sneak):
    opened = 'JC_BEILANG_OPEN active=1 slabs=55 rails=120 collision=1'
    closed = 'JC_BEILANG_OPEN active=0 slabs=55 rails=120 collision=0'
    require(0 <= text.find('JC_DRAINED') < text.find(opened) < text.find('JC_PALACE_COMPLETE'),
            'north stair must deploy on low water only')
    rows = re.findall(r'JC_BEILANG stop=(\d+) down=(\d) key=(\w+) pos=X=([-.0-9]+) '
                      r'Y=([-.0-9]+) Z=([-.0-9]+) tip=([^\r\n]+)', text)
    sequence = [(i, 0) for i in range(1, 8)]
    if sneak:
        sequence = [(1, 0), (2, 0), (0, 0)] + sequence
        require(text.count('JC_BEILANG_RETRY wedge=1 drained=1') == 1, 'R must keep low water and wedge')
        require(text.find('JC_BEILANG stop=2 ') < text.find('JC_BEILANG_RETRY') < text.find('JC_BEILANG stop=0 '),
                'retry must start on the rest and return via the arm')
    else:
        sequence.extend((i, 1) for i in range(7, -1, -1))
        require(text.find('JC_SLUICE opened') < text.find('JC_BEILANG stop=7 down=1'), 'wheel before return')
    require([(int(i), int(down)) for i, down, *_ in rows] == sequence, 'unexpected northern route')
    points = [(0,2180,0), (0,4600,150), (1320,4600,775), (2460,4600,1400),
              (2460,4180,1400), (1410,4180,1400), (1410,2590,1400), (1850,2590,1400)]
    for i, down, key, x, y, z, tip in rows:
        index = int(i)
        a, b, c = points[index]
        require(abs(float(x)-a)<30 and abs(float(y)-b)<30 and abs(float(z)-92-c)<8,
                f'wrong landing at {index}')
        flight = index in ((1, 2) if down=='1' else (2, 3))
        require(key == (('S' if down=='1' else 'W') if flight else 'walk'), f'wrong input at {index}')
        if 1 <= index <= 6:
            require('按 ' in tip and ('北廊' in tip or '偏殿' in tip), tip)
    require(0 <= text.find('JC_PALACE_COMPLETE') < text.find('JC_BEILANG stop=1 down=0') <
            text.find('JC_BEILANG stop=7 down=0') < text.find('JC_STEP 17 ') <
            text.find('JC_RAFTERS ready=1') < text.find(closed) <
            text.find(opened, text.find(closed)) < text.find('JC_SLUICE opened'),
            'north stair must reconnect after the loft and before the sluice')
    require(text.find('JC_STEP 21 ') > text.find('JC_BEILANG stop=0 down=1' if not sneak else 'JC_SLUICE opened'),
            'return leg incomplete')
    print('PASS north', 'retry via R and alternate exit' if sneak else 'W up and S down')


def verify(base, sneak, north=False):
    name='sneak' if sneak else 'run'
    text=(base/(name+'.txt')).read_text(errors='replace')
    require('LogExit: Exiting.' in text and 'L_JinCi_Detail' in text and
            not re.search('JC_FAIL|: Error:|Fatal error|Ensure condition failed',text),name)
    if north:
        verify_north(text, sneak)
    inspect_loft(name,text,puppet=XIANYIN)
    first=2 if sneak else 0
    mask=1<<first
    order=[first,1,2-first]
    require(re.findall(r'JC_KNOT id=(\d+)',text)==list(map(str,order)),'knot sequence')
    expected=['JC_WALK_COMPLETE','JC_SHRINE','JC_PALACE_COMPLETE','JC_JIETAI shelves=2 depth=224 steps=6',
              'JC_XISUO gap=320 drop=210 steps=6 strip=120',f'JC_KNOT id={first} mask={mask}']
    if sneak:
        expected.append('JC_LOFT_FALL mask=4')
    require(text.count('JC_LOFT_FALL ')==int(sneak),'unexpected fall count')
    expected += [f'JC_JIETAI_LAND side={first} ',f'JC_JIETAI_UP side={first} ']
    if sneak:
        expected += ['JC_KNOT id=1 mask=6','JC_XISUO_CATCH','JC_XISUO_RETURN']
    else:
        expected += ['JC_XISUO_JUMP','JC_XISUO_LAND','JC_KNOT id=1 mask=3']
    expected += [f'JC_KNOT id={2-first} mask=7','JC_RAFTERS_COMPLETE order='+''.join(map(str,order)),
                 'JC_SLUICE opened','JC_ZHADAO open=1 boards=10 edges=20 collision=1','JC_STEP 22 ']
    if sneak:
        expected += ['JC_ZHADAO_CROSS ','JC_STEP 23 ','JC_FLUSH cleared=1']
    else:
        require('JC_ZHADAO_CROSS' not in text,'direct route')
        expected.append('JC_STEP 23 ')
    expected += ['JC_STEP 24 ','JC_ZHADAO open=0 boards=10 edges=20 collision=0',
                 'JC_SANCTUM_PASS mask=3','JC_ENDING_LOAD','JC_PASS full court traversal']
    cursor=0
    for key in expected:
        index=text.find(key,cursor)
        require(index>=0,f'{name} missing or out of sequence: {key}')
        cursor=index+len(key)
    require(text.find('JC_ZHADAO open=1')>text.find('JC_SLUICE opened'),'path opened before sluice')
    for key,goal in [('JIETAI_LAND','返梯'),('JIETAI_UP','廊')]:
        line=re.search('JC_'+key+r' [^\r\n]+',text)[0]
        require(f'mask={mask} ' in line and goal in line,line)
    print('PASS',name,'order',order,'direct' if not sneak else 'catch, return, bypass and flush')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('--north',action='store_true',help='require both northern stair traversals')
    args=parser.parse_args()
    for alt in (False,True):
        verify(args.base,alt,args.north)
