"""Exhaustive reference checks for the two puzzles in Design/02-关卡与谜题.md.

Run with python3 -B Prep/UE59/test_shrine_puzzles.py. No Unreal runtime needed.
"""

from collections import deque
from itertools import product
import unittest


# Pillars are stored in east, south, west, north order. Each faces N/E/S/W.
INWARD = (3, 0, 1, 2)


def murals(state):
    east, south, west, north = state
    return (
        east == 0,
        south == (east + 2) % 4,
        west == (south + 1) % 4,
        north == 1,
    )


def rotations(state):
    for i, side in enumerate("东南西北"):
        yield side, state[:i] + ((state[i] + 1) % 4,) + state[i + 1:]


def cups(state):
    large, small = state
    to_small = min(large, 3 - small)
    to_large = min(small, 5 - large)
    yield "满大", (5, small)
    yield "满小", (large, 3)
    yield "空大", (0, small)
    yield "空小", (large, 0)
    yield "大转小", (large - to_small, small + to_small)
    yield "小转大", (large + to_large, small - to_large)


def shortest_paths(start, actions):
    """Return one shortest sequence of taps per state, excluding reset."""
    queue = deque([start])
    paths = {start: ()}
    while queue:
        state = queue.popleft()
        for label, destination in actions(state):
            if destination not in paths:
                paths[destination] = paths[state] + (label,)
                queue.append(destination)
    return paths


class PuzzleTests(unittest.TestCase):
    def test_murals(self):
        possible = set(product(range(4), repeat=4))
        solutions = [s for s in possible if all(murals(s))]
        self.assertEqual(solutions, [(0, 2, 3, 1)])
        paths = shortest_paths(INWARD, rotations)
        self.assertEqual(set(paths), possible)
        self.assertEqual(paths[solutions[0]], tuple("东南南西西北北北"))
        # No set of only three right-facing heads can open the next door.
        for i in range(4):
            partial = list(solutions[0])
            partial[i] = INWARD[i]
            self.assertFalse(all(murals(partial)))

    def test_cups(self):
        paths = shortest_paths((0, 0), cups)
        goal = (4, 3)
        self.assertEqual(paths[goal], ("满大", "大转小", "空小", "大转小", "满大", "大转小"))
        self.assertEqual(len(paths), 16)
        for state in paths:
            # Even without the reset action, every legal save can still be solved.
            self.assertIn(goal, shortest_paths(state, cups))
            for action, result in cups(state):
                self.assertTrue(0 <= result[0] <= 5 and 0 <= result[1] <= 3)
                if "转" in action:
                    self.assertEqual(sum(result), sum(state))
                    self.assertTrue(result[0] in (0, 5) or result[1] in (0, 3))


if __name__ == "__main__":
    unittest.main(verbosity=2)
