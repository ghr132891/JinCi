"""Cypress tiles loaded by name must be included when cooking the game."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


class Zhongbai(unittest.TestCase):
    def test_cypress_tiles(self):
        cfg=(ROOT/'Config/DefaultGame.ini').read_text().split('[/Script/UnrealEd.ProjectPackagingSettings]')[1]
        packaging=cfg.split('\n[')[0].splitlines()
        for folder,tiles in (('Langbai',('0_0','1_0')),('Zhongbai',('1_1',))):
            self.assertEqual(packaging.count(f'+DirectoriesToAlwaysCook=(Path="/Game/{folder}")'),1)
            for tile in tiles:
                asset=ROOT/f'Content/{folder}/SM_{folder}_{tile}.uasset'
                self.assertTrue(asset.is_file() and asset.stat().st_size>0)
