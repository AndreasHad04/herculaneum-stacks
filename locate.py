"""locate.py SAMPLE Z Y X                which layer passes through a point of the scan, and where on its mesh
locate.py SAMPLE SEGMENT_FOLDER       which layers a tifxyz segment of yours lies on
locate.py SAMPLE SEGMENT_FOLDER --csv numbers.csv   the same for every node: row, column, layer, distance, distance of the next layer

SAMPLE is a block you have fetched with get.py, for example cass94snumero_upper. Coordinates are full resolution voxels of its public volume.
A segment that lies on more than one layer changes sheet somewhere, or our layer does."""
import argparse
import csv
import re
from pathlib import Path

import numpy as np
import tifffile
from scipy.spatial import cKDTree


def load(folder):
    q = np.stack([tifffile.imread(folder / f'{c}.tif') for c in 'zyx'], -1).astype(np.float32)
    return q, (q > 0).all(-1)


def layers(sample):
    """points of all layers, four for every cell of the meshes, with layer, row and column"""
    P, L, R = [], [], []
    for d in sorted((sample / 'layers').iterdir()):
        q, ok = load(d)
        t = int(re.search(r'_l(\d+)$', d.name)[1])
        for a, b in ((0, 0), (0, .5), (.5, 0), (.5, .5)):
            i, j = int(a > 0), int(b > 0)
            n, m = q.shape[0] - i, q.shape[1] - j
            c = [(q[y:y + n, x:x + m], ok[y:y + n, x:x + m]) for y in {0, i} for x in {0, j}]
            g = np.logical_and.reduce([v for _, v in c])
            P.append(np.mean([u for u, _ in c], 0)[g])
            L.append(np.full(int(g.sum()), t))
            r = np.argwhere(g).astype(float)
            R.append(r + (a, b))
    return np.concatenate(P), np.concatenate(L), np.concatenate(R)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('sample', type=Path)
    ap.add_argument('what', nargs='+')
    ap.add_argument('--csv', type=Path)
    a = ap.parse_args()
    P, L, R = layers(a.sample)
    tree = cKDTree(P)
    point = len(a.what) == 3
    if point:
        q, ok = np.array([[float(v) for v in a.what]], np.float32), np.ones(1, bool)
    else:
        q, ok = load(Path(a.what[0]))
    x = q[ok]
    d, k = tree.query(x, k=24)
    best = L[k[:, 0]]
    other = np.where(L[k] != best[:, None], d, np.inf).min(1)              # inf: no other layer among the nearest points
    if point:
        print(f'layer {best[0]}, {d[0, 0]:.1f} voxels away, row {R[k[0, 0]][0]:.1f}, column {R[k[0, 0]][1]:.1f} of its mesh')
        return
    near = d[:, 0] < 12
    v, n = np.unique(best[near], return_counts=True)
    print(f'{near.mean() * 100:.1f} percent of the {len(x)} nodes lie within 12 voxels of a layer')
    for t, c in sorted(zip(v, n), key=lambda s: -s[1]):
        if c > 0.002 * len(x):
            print(f'layer {t}: {c / len(x) * 100:.1f} percent')
    if a.csv:
        i = np.argwhere(ok)
        with open(a.csv, 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['row', 'column', 'layer', 'distance', 'distance_next_layer'])
            w.writerows([r, c, t if g else '', round(float(e), 1), '' if np.isinf(o) else round(float(o), 1)] for (r, c), t, g, e, o in zip(i, best, near, d[:, 0], other))


if __name__ == '__main__':
    main()
