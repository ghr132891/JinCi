"""Offline rules model for Design/03-敌人与首领.md §5.

Run with python3 -B Prep/UE59/test_finale.py. Inputs are resolved encounters
(e.g. the player evaded a ring, or an imprint reached its target). This does
not simulate UE movement, targeting, input timing, animation or rendering.
"""

from dataclasses import dataclass
from itertools import product
import unittest


@dataclass(frozen=True)
class Preparation:
    wedge: bool = False
    pillar: bool = False


@dataclass
class Attempt:
    available: Preparation = Preparation()
    taint: int = 1000
    hp: int = 100
    clean: bool = False
    broken: bool = False
    phase: int = 1
    limit: int = 1000
    missed: int = 0
    open_until: int = 0
    resume_at: int = 0
    last_frame: int = -1
    victories: int = 0

    @property
    def period(self):
        return 14000 if self.phase == 1 else 12000

    def retry(self):
        if self.victories:
            raise ValueError("A completed journey can be replayed only in a separate snapshot")
        return Attempt(self.available)

    def finished_or_changed(self, ms):
        if not self.taint:
            self.victories += 1
            return True
        if self.phase == 1 and self.taint <= 500:
            self.phase = 2
            self.limit = min(500, self.limit)
            self.missed = self.open_until = 0
            self.resume_at = ms + 2000
            return True
        return False

    def frame(self, ms, *, q=False, g=False, ring=None, imprint=False,
              wave=False, wet_second=False, cycle_end=False):
        """Settle all events for one simulation time, in priority order.

        Ring outcomes are 'echo', 'hit', or 'avoid'. The caller samples each
        pulse, wave, second in water and cycle boundary at most once.
        """
        if ms <= self.last_frame or ms < self.resume_at or self.victories or not self.hp:
            return
        self.last_frame = ms
        if q and self.available.wedge:
            self.clean = True
        if g and self.available.pillar and not self.broken:
            self.broken = True
            self.taint = max(0, self.taint - 500)
            self.limit = self.taint
            if self.finished_or_changed(ms):
                return
        if ring == "echo":
            self.taint = max(0, self.taint - 50)
            self.open_until = ms + 4000
            self.missed = 0
        elif ring in ("hit", "avoid") and not self.broken:
            self.missed += 1
            if self.missed == 2:
                self.open_until = ms + 4000
                self.missed = 0
        if imprint and (self.broken or ms < self.open_until):
            self.taint = max(0, self.taint - 25)
        if self.finished_or_changed(ms):
            return
        # Only one ordinary contact per frame. Water is independent.
        ordinary = 30 if wave else (20 if ring == "hit" else 0)
        if ring == "echo":
            ordinary = 0
        self.hp = max(0, self.hp - ordinary - (3 if wet_second and not self.clean else 0))
        if self.hp and cycle_end and not self.clean:
            self.taint = min(self.limit, self.taint + 15)


PREPARATIONS = tuple(Preparation(*flags) for flags in product((False, True), repeat=2))


def dry_route(battle, use_tools):
    """Avoid every ring, take up to four imprints per opening, retreat to a dry step.

    Use a fixed budget of 48 stamina per opening. No player regen is assumed
    during action windows. The shortest available rest is 8 s, more than the
    0.75 s delay plus the 1.92 s needed to replenish 48 stamina.
    """
    if use_tools:
        battle.frame(0, q=True, g=True)
    start = battle.resume_at
    for cycle in range(1, 41):
        phase = battle.phase
        end = start + battle.period
        battle.frame(start + 2000, ring="avoid")
        if battle.broken or battle.open_until > start + 2000:
            for i in range(4):
                battle.frame(start + 2700 + i * 420, imprint=True)
                if battle.victories:
                    return cycle
                if phase != battle.phase:
                    break
        if phase != battle.phase:
            start = battle.resume_at
        else:
            battle.frame(end, cycle_end=True)
            start = end
    raise AssertionError("Could not clear the hall in 40 cycles")


class FinaleTests(unittest.TestCase):
    def test_possession_alone_does_nothing(self):
        for prep in PREPARATIONS:
            battle = Attempt(prep)
            battle.frame(0, imprint=True)
            self.assertEqual((battle.taint, battle.phase, battle.clean, battle.broken),
                             (1000, 1, False, False))

    def test_four_openers_and_missing_commands(self):
        for prep in PREPARATIONS:
            with self.subTest(prep=prep):
                battle = Attempt(prep)
                battle.frame(0, q=True, g=True)
                self.assertEqual((battle.clean, battle.broken), (prep.wedge, prep.pillar))
                self.assertEqual((battle.taint, battle.phase),
                                 (500, 2) if prep.pillar else (1000, 1))

    def test_tool_order_and_transition_lockout(self):
        for first in ("q", "g", "both"):
            battle = Attempt(Preparation(True, True))
            battle.frame(0, q=first != "g", g=first != "q")
            if first == "g":
                battle.frame(1999, q=True)
                self.assertFalse(battle.clean)
            battle.frame(2000, q=True, g=True)
            battle.frame(4000, q=True, g=True)
            self.assertEqual((battle.clean, battle.broken, battle.phase, battle.taint),
                             (True, True, 2, 500))

    def test_every_pillar_threshold(self):
        for taint in range(1, 1001):
            battle = Attempt(Preparation(pillar=True), taint=taint,
                             phase=1 if taint > 500 else 2)
            battle.frame(0, g=True)
            battle.frame(2500, g=True, cycle_end=True)
            self.assertEqual(battle.taint, max(0, taint - 500))
            self.assertEqual(battle.victories, int(taint <= 500))
            if taint > 500:
                self.assertEqual((battle.phase, battle.limit), (2, taint - 500))

    def test_phase_ceiling_and_recovery_after_late_pillar(self):
        battle = Attempt(Preparation(True, True), taint=510)
        battle.frame(0, ring="echo")
        self.assertEqual((battle.taint, battle.phase, battle.open_until), (460, 2, 0))
        for t in (14000, 26000, 38000):
            battle.frame(t, cycle_end=True)
        self.assertEqual(battle.taint, 500)
        battle = Attempt(Preparation(True, True), taint=760)
        battle.frame(0, g=True)
        battle.frame(3000, imprint=True)
        battle.frame(14000, cycle_end=True)
        self.assertEqual(battle.taint, 250)
        battle.frame(26000, cycle_end=True)
        self.assertEqual(battle.taint, 260)
        battle.frame(27000, imprint=True)
        battle.frame(38000, q=True, wet_second=True, cycle_end=True)
        self.assertEqual((battle.taint, battle.hp), (235, 100))

    def test_window_expiry_and_duplicate_frame(self):
        battle = Attempt()
        battle.frame(2000, ring="echo")
        battle.frame(2000, ring="echo")
        battle.frame(5999, imprint=True)
        battle.frame(6000, imprint=True)
        self.assertEqual(battle.taint, 925)
        battle.frame(14000, cycle_end=True)
        battle.frame(14000, cycle_end=True)
        self.assertEqual(battle.taint, 940)

    def test_final_imprint_beats_same_frame_wave_and_recovery(self):
        battle = Attempt(phase=2, taint=25, hp=10, open_until=4000, limit=500)
        battle.frame(1000, imprint=True, wave=True, cycle_end=True)
        battle.frame(2000, imprint=True, wave=True, cycle_end=True)
        self.assertEqual((battle.taint, battle.hp, battle.victories), (0, 10, 1))
        with self.assertRaises(ValueError):
            battle.retry()

    def test_retry_restores_exploration_only(self):
        for prep in PREPARATIONS:
            battle = Attempt(prep)
            battle.frame(0, q=True, g=True)
            for t in (8000, 22000, 36000, 50000):
                battle.frame(t, wave=True)
            self.assertEqual(battle.hp, 0)
            before = battle.taint
            battle.frame(51000, ring="echo")
            self.assertEqual(battle.taint, before)
            self.assertEqual(battle.retry(), Attempt(prep))

    def test_clean_water_does_not_stop_waves_or_open_armor(self):
        battle = Attempt(Preparation(wedge=True))
        battle.frame(1000, wet_second=True)
        self.assertEqual(battle.hp, 97)
        battle.frame(2000, q=True, wet_second=True)
        battle.frame(3000, imprint=True)
        battle.frame(8000, wave=True, wet_second=True)
        self.assertEqual((battle.hp, battle.taint, battle.broken), (67, 1000, False))

    def test_every_route_can_win_without_echo(self):
        expected_cycles = {
            Preparation(): 28,
            Preparation(wedge=True): 20,
            Preparation(pillar=True): 6,
            Preparation(True, True): 5,
        }
        for prep in PREPARATIONS:
            for use_tools in (False, True):
                with self.subTest(prep=prep, use_tools=use_tools):
                    battle = Attempt(prep)
                    cycles = dry_route(battle, use_tools)
                    self.assertEqual(cycles, expected_cycles[prep] if use_tools else 28)
                    self.assertEqual((battle.taint, battle.hp, battle.victories), (0, 100, 1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
