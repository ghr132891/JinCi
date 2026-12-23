"""The runtime can ignore a stale cache. A release check must flag it."""
from configparser import ConfigParser
from pathlib import Path
import struct
import re
import sys
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Tools"))
import gate_sky_check as sky


class GateSkyTests(unittest.TestCase):
    def test_incomplete_frame_is_not_a_lighting_reference(self):
        log = ("JC_CHUGUANG frame=1 sky=0 shaders=1 textures=0 meshes=0\n"
               "JC_CHUGUANG frame=23 sky=0 shaders=0 textures=0 meshes=0\n"
               "JC_CHUGUANG frame=41 sky=1 shaders=0 textures=0 meshes=0\n")
        self.assertTrue(sky.pending(log, 9))
        self.assertFalse(sky.pending(log, 23))
        self.assertTrue(sky.pending(log, 54))
        with self.assertRaises(ValueError):
            sky.pending("", 9)

    def test_mac_startup_only(self):
        ini = ConfigParser()
        ini.read(sky.ROOT / "Config/Mac/MacEngine.ini")
        self.assertEqual(ini.getint("SystemSettings", "r.SkyLight.UsePreFiltered"), 1)
        self.assertEqual(ini.getint("SystemSettingsEditor", "r.SkyLight.UsePreFiltered"), 0)

    def test_reviewed_map_and_light(self):
        self.assertEqual((zlib.crc32(sky.DETAIL.read_bytes()), sky.validate(sky.SKY.read_bytes())),
                         sky.reviewed())

    def test_court_uses_its_own_irradiance(self):
        source=(sky.ROOT / "Source/JinCi/GateSky.cpp").read_text()
        expected=int(re.search(r"\bCourtCRC=0x([0-9a-f]{8})\b",source)[1],16)
        self.assertNotEqual(expected,sky.reviewed()[1])
        self.assertEqual(sky.validate((sky.SKY.parent/"CourtSky.jcsky").read_bytes()),expected)

    def test_invalid_readback(self):
        data = sky.SKY.read_bytes()
        for bad in (data[:-1], data + b"\0", bytes(4) + data[4:]):
            with self.assertRaises(ValueError):
                sky.validate(bad)
        for pos, fmt, value in ((8, "f", 0), (24, "f", float("nan")),
                                (sky.HEADER.size, "e", float("inf")), (-8, "e", -1)):
            bad = bytearray(data)
            struct.pack_into("<" + fmt, bad, pos, value)
            with self.assertRaises(ValueError):
                sky.validate(bad)

    def test_face_order_and_content(self):
        data = sky.SKY.read_bytes()
        face = 128 * 128 * 8
        start = sky.HEADER.size
        for replacement in (bytes(face), data[start+face:start+2*face]):
            with self.assertRaises(ValueError):
                sky.validate(data[:start] + replacement + data[start+face:])
        swapped = data[:start] + data[start+face:start+2*face] + data[start:start+face] + data[start+2*face:]
        self.assertNotEqual(sky.validate(swapped), sky.reviewed()[1])
