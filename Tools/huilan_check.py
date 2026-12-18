"""UE first-channel oblique water, including fixed-camera reflection motion."""
from pathlib import Path
import argparse

import numpy as np
from check_playtest import require
from piaoxing_check import paired_views, wet_leaf
from quying_check import frame


def motion(base, side, times):
    # Fixed, unobstructed section of the channel. The banks, floating leaves
    # and marked crossing are deliberately outside this rectangle.
    series = np.stack([frame(base, side, shot)[250:421, 260:645].mean(axis=2, dtype=np.float32)
                       for shot in times])
    require(len({f.tobytes() for f in series}) == len(times), side+' repeated water frame')
    # Remove the static gradient. Compare whole-row motion with pixel motion.
    # This penalizes straight bands which brighten across the channel together.
    signal = series - series.mean(axis=0)
    amplitude = signal.std()
    require(amplitude > 1., side+' flat reflection')
    coherence = signal.mean(axis=2).std()/amplitude
    changes = abs(np.diff(series, axis=0))
    step = changes.mean()
    p99 = np.percentile(changes, 99)
    print(f'{side} luma={series.mean():.3f} row ratio={coherence:.3f} '
          f'amplitude={amplitude:.3f} step={step:.3f} p99={p99:.2f}')
    require(.2 < step < 2.5 and p99 < 10., side+' stalled or flashing waves')
    return series.mean(), coherence, amplitude, step


def check(base):
    shots = 'Play Eddy Approach Channel Across Lip Ink Second Ripple'.split()
    times = [f'Time{i:02}' for i in range(24)]
    paired_views(base, shots, times, huilan=True)
    for shot in shots:
        old, new = (frame(base, side, shot) for side in ('before', 'after'))
        require(min(old.std(), new.std()) > 6, shot+' blank')
        diff = abs(new-old)
        delta = diff.mean()
        print(f'{shot} mean absolute RGB change={delta:.4f}')
        if shot == 'Eddy':
            a, b = wet_leaf(old), wet_leaf(new)
            require(a.sum() > 7500 and (a ^ b).sum() < .04*a.sum() and delta < .25, 'changed leaf contact')
        elif shot in ('Ink', 'Second'):
            require(delta < .25, shot+' changed water outside first reach')
        elif shot == 'Play':
            require(delta < .6 and diff[-110:].mean() < .45, 'route or HUD')
        elif shot in ('Ripple', 'Channel'):
            require(.1 < delta < 3., shot+' missing or excessive motion')
    old, new = (motion(base, side, times) for side in ('before', 'after'))
    require(abs(new[0]-old[0]) < 2., 'large exposure change')
    require(new[1] < .85*old[1], 'horizontal bands remain')
    require(.8 < new[2]/old[2] < 1.6 and .8 < new[3]/old[3] < 1.35, 'wave energy changed too far')
    print('Huilan OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    check(parser.parse_args().base)
