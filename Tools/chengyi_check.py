"""Track the luminous spring through the 1.45 UE reel, before video compression.

Run after bash Tools/regalia_reel.sh --chengyi. Face shot 90..179 excludes
the lamp by design. This complements the mesh ray test with actually visible
pixels, including the opening petals, ring, pool and changing light.
"""
from pathlib import Path
from math import dist
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REEL = ROOT / "Saved/Chengyi/reel"
# Half-open boxes cover the complete motion in each shot, excluding the
# other cyan markers below the spring that appear when the petals open.
SHOTS = [(0, (551, 399, 723, 558)),
         (180, (598, 539, 723, 663)),
         (270, (483, 354, 634, 521))]


def largest_patch(mask):
    """Use the largest four-connected part of the glow, ignoring glints."""
    ys, xs = np.nonzero(mask)
    left = set(zip(xs.tolist(), ys.tolist()))
    best = []
    while left:
        cluster = [left.pop()]
        for x, y in cluster:
            for neighbor in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if neighbor in left:
                    cluster.append(neighbor)
                    left.remove(neighbor)
        if len(cluster) > len(best):
            best = cluster
    return np.array(best)


def inspect(start, box):
    last = None
    sizes = []
    drift = 0.
    for i in range(start, start + 90):
        file = REEL / f"Regalia_{i:04d}.png"
        with Image.open(file) as image:
            assert image.size == (1280, 800), file
            rgb = np.asarray(image.crop(box).convert("RGB"), dtype=np.int16)
        r, g, b = np.moveaxis(rgb, -1, 0)
        pixels = largest_patch((g > 232) & (b > 215) & (r > 155) & (r < 245) & (g-r > 9))
        assert len(pixels) >= 120, (file, "dim or obscured spring", len(pixels))
        w, h = rgb.shape[1], rgb.shape[0]
        assert (pixels.min(0) > 0).all() and (pixels.max(0) < (w-1,h-1)).all(), file
        center = pixels.mean(0)
        if last is not None:
            step = dist(center, last)
            assert step < 5., (file, "discontinuous motion", step)
            drift = max(drift, step)
        last = center
        sizes.append(len(pixels))
    print(f"Frames {start:03d}..{start+89:03d}  area {min(sizes)}..{max(sizes)} px  "
          f"max centroid step {drift:.3f} px")


if __name__ == "__main__":
    for shot in SHOTS:
        inspect(*shot)
    print("JC_CHENGYI_SPRING frames=270/270")
