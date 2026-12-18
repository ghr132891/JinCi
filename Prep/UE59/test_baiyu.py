"""Guard south cypress isolation and both LODs."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Tools'))
from baiyu_check import compare


class Baiyu(unittest.TestCase):
    def test_isolation(self):
        beds=[f'verts=10 indices=24 hash={i} collision=0' for i in range(40)]
        new=beds.copy()
        new[26]=new[26].replace('hash=26','hash=abc')
        old=beds,'old',['visible']
        compare(old,(new,'new',['visible']))
        for i in range(40):
            if i==26:
                continue
            corrupt=new.copy()
            corrupt[i]+=' moved'
            with self.subTest(bed=i),self.assertRaises(ValueError):
                compare(old,(corrupt,'new',['visible']))

    def test_both_levels(self):
        beds=['verts=10 indices=24 hash=old collision=0']*40
        old=beds,'old',['visible']
        new=beds.copy()
        new[26]=new[26].replace('hash=old','hash=new')
        shifted=beds.copy()
        shifted[26]+=' moved'
        for bad in ((beds,'new',['visible']),(new,'old',['visible']),
                    (shifted,'new',['visible']),(new,'new',['missing']),
                    (new[:-1],'new',['visible'])):
            with self.assertRaises(ValueError):
                compare(old,bad)
