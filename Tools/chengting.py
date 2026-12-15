"""Chengting. Re-sample the Yihe plants while preserving each root and the stonework.

Blender -b --factory-startup --python-exit-code 1 -P Tools/chengting.py
Repeat with -- --check for an FBX round trip or -- --publish for a new master.
"""
from pathlib import Path
import sys
import shutil

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'Tools'))
out = root/'Saved/Chengting/mesh'


class Range:
    def __init__(self, target, part):
        self.target = target
        self.bank = part == 'Bank'
        self.add = target.add

    def tube(self, points, radii, c, m, n=7):
        # Preserve the whole spine, including the water crossing.
        sides = 3 if m=='Leaf' else min(n,5)
        if not self.bank and points[0][2] < 0:
            sides = n
        self.target.tube(points,radii,c,m,sides)

    def ell(self, center, radii, c, m, n=10, rings=5):
        self.target.ell(center,radii,c,m,min(n,7),min(rings,3))

    def leaf_uv(self, v, faces, dye, uv):
        if self.bank:
            # Folded blades retain the central rib, root, shoulder and tip.
            n = (len(v)-1)//3
            rows = {3:(0,1),5:(0,2,4),8:(0,3,5,7)}[n]
            idx = [3*i+j for i in rows for j in range(3)] + [3*n]
            fs = []
            for k in range(3,len(idx)-1,3):
                fs.extend(((k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)))
            k = len(idx)-1
            fs.extend(((k-3,k,k-2),(k-2,k,k-1)))
        elif uv[0][0] < 4:
            assert len(v)==81
            idx = [9*i+j for i in (0,3,6,8) for j in (0,4,8)]
            fs = [(k-4,k-3,k,k-1) for k in (4,5,7,8,10,11)]
            if uv[0][0] > uv[1][0]:
                fs = [face[::-1] for face in fs]
        else:
            # Each ray shares the pad centre. Retain both sides of its notch
            # and a ring of shoulder vertices so the surface still cups.
            ribs = {4.5:13,6.5:10,8.5:7}[uv[0][0]]
            n = 6 if ribs==13 else 5
            count = (len(v)-1)//(n+1)
            step = (count-1)//ribs
            assert step in (3,11) and count==step*ribs+1
            columns = [i*step+j for i in range(ribs) for j in ((0,5) if step==11 else (0,1,2))]
            columns.append(count-1)
            idx,fs = [0],[]
            for col in columns:
                k = len(idx)
                idx.extend([1+col*n+n-4,1+col*n+n-2])
                if k>1:
                    fs.extend(((0,k-2,k),(k-2,k-1,k+1,k)))
        self.target.leaf_uv([v[i] for i in idx],fs,[dye[i] for i in idx],[uv[i] for i in idx])


if __name__ == '__main__':
    import yihe
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if not args:
        yihe.generate('Chengting',out,Range)
    else:
        from tingying_check import check
        assert args in (['--check'],['--publish'])
        study = out/'study.blend'
        slots = {'SM_ChengtingBank':['Stone','Leaf','Wood'],'SM_ChengtingLilies':['Leaf']}
        check(study,directory=out,expected=slots,floating='SM_ChengtingLilies')
        if '--publish' in args:
            master = root/'Art/JinCi_Chengting.blend'
            with study.open('rb') as src, master.open('xb') as dst:
                shutil.copyfileobj(src,dst)
            assert master.read_bytes()==study.read_bytes()
