"""Measures sets of traced sheets of one flat block against its scan, all of them on the same planes with the same rules.

    python compare.py PHerc1756p mine=path/to/my_sheets other=path/to/other_sheets[,path/to/more]

A set is one or more folders of tifxyz surfaces (every surface a folder with x.tif, y.tif, z.tif and meta.json), in the
voxels of the public volume. Sheets whose meta.json names the earlier export of the scan (mirrored in y) are carried over. Printed for every set:

  reached      share of the papyrus that has a sheet within 0.075 mm
  on papyrus   share of the sheet lines that lie on papyrus (papyrus within 2 voxels)
  close        share of the sheet lines with another sheet of the same set closer than 0.05 mm. Either one sheet drawn twice
               or two sheets pressed together, the distance alone cannot tell which

A sheet that skips to its neighbour half way does not show in these numbers, the page has the skips.

The planes lie in compare/planes as PNG files, cut out of the public volume (planes.json holds the volume, the height of
every plane, the corner of the cut and the grey level that counts as papyrus). The files with _block in their name say where
the block is: the shell of the sample holder is bright too, but it is no papyrus. The planes of PHerc1756p come with the
repository, those of the other blocks (40 to 100 MB each) are fetched from its release page the first time they are needed.
--check reads the planes from the volume again.
--judge name=folder adds the share of the surface of somebody else's sheets that stays on one sheet of the set.
"""
import argparse
import hashlib
import json
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import tifffile
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent


def load_sheet(folder, earlier=None):
    """points (rows, columns, z y x) and a mask of the valid ones. A sheet traced on an earlier export of the scan (the
    time stamp of the volume in meta.json) is carried into the voxels of the public one: earlier holds factor and shift"""
    q = np.stack([tifffile.imread(folder / f'{c}.tif') for c in 'zyx'], -1).astype(np.float32)
    ok = (q > 0).all(-1) & np.isfinite(q).all(-1)
    if earlier and (folder / 'meta.json').exists():
        volume = str(json.loads((folder / 'meta.json').read_text()).get('volume', ''))
        for stamp, axes in earlier.items():
            if stamp in volume:
                q = np.where(ok[..., None], q * [axes[c][0] for c in 'zyx'] + [axes[c][1] for c in 'zyx'], q).astype(np.float32)
    return q, ok


def load_set(folders, earlier=None):
    out = []
    for f in folders.split(','):
        for d in sorted(Path(f).expanduser().iterdir()):
            if (d / 'z.tif').exists():
                q, ok = load_sheet(d, earlier)
                if min(q.shape[:2]) > 1 and ok.any():
                    out.append((d.name, q, ok))
    return out


def area_cm2(q, ok, um):
    """summed area of the triangles between valid points"""
    a, b, c, d = q[:-1, :-1], q[:-1, 1:], q[1:, :-1], q[1:, 1:]
    g = ok[:-1, :-1] & ok[:-1, 1:] & ok[1:, :-1] & ok[1:, 1:]
    s = np.linalg.norm(np.cross(b - a, c - a), axis=-1) + np.linalg.norm(np.cross(b - d, c - d), axis=-1)
    return float(s[g].sum()) / 2 * (um * 1e-4) ** 2


def cut(q, ok, z):
    """line segments (n, 2, y x) where a sheet crosses the plane z"""
    up = (q[..., 0] >= z).view(np.uint8)
    n = up[:-1, :-1] + up[:-1, 1:] + up[1:, :-1] + up[1:, 1:]  # corners above the plane, a cell with 1 to 3 of them crosses it
    i, j = np.nonzero((n > 0) & (n < 4) & ok[:-1, :-1] & ok[:-1, 1:] & ok[1:, :-1] & ok[1:, 1:])
    a, b, c, d = q[i, j], q[i, j + 1], q[i + 1, j], q[i + 1, j + 1]
    out = []
    for tri in ((a, b, c), (b, d, c)):
        t = np.stack(tri, 1)
        h = t[..., 0] - z
        m = (h.min(1) < 0) & (h.max(1) >= 0)
        t, h = t[m], h[m]
        if not len(t):
            continue
        ends = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            over = (h[:, i] < 0) != (h[:, j] < 0)
            f = h[:, i] / np.where(over, h[:, i] - h[:, j], 1)
            ends.append(np.where(over[:, None], t[:, i, 1:] + f[:, None] * (t[:, j, 1:] - t[:, i, 1:]), np.nan))
        ends = np.stack(ends, 1)
        order = np.argsort(np.isnan(ends[..., 0]), 1)[:, :2]
        out.append(np.take_along_axis(ends, order[..., None], 1))
    return np.concatenate(out) if out else np.zeros((0, 2, 2), np.float32)


def draw(lines, corner, shape, margin):
    """the pixels of a line in a window that ends MARGIN pixels beside it, and that window (rows, columns)"""
    p = np.rint(lines - corner).astype(np.int32)
    lo = np.clip(p.min((0, 1)) - margin, 0, shape)
    hi = np.clip(p.max((0, 1)) + margin + 1, 0, shape)
    im = np.zeros(np.maximum(hi - lo, 0), np.uint8)
    if im.size:
        cv2.polylines(im, list((p - lo)[..., ::-1]), False, 1, 1)
    return im > 0, (slice(lo[0], hi[0]), slice(lo[1], hi[1]))


def one_plane(sheets, z, im, info, block=None):
    """the counts of one plane in pixels, and for every sheet that crosses it its line, a window round it and in that window the parts that are off the papyrus or beside another sheet"""
    near, close = 75 / info['voxel_um'], 50 / info['voxel_um']
    pap = cv2.morphologyEx((im > info['level']).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    if block is not None:
        pap[block == 0] = 0
    beside = cv2.distanceTransform(1 - pap, cv2.DIST_L2, 5) > 2
    here, count = [], np.zeros(im.shape, np.int16)
    for name, q, ok in sheets:
        lines = cut(q, ok, z)
        if len(lines):
            w, box = draw(lines, np.array(info['corner'], np.float32), im.shape, int(close) + 3)
            if w.any():
                here.append((name, lines, w, box))
                count[box] += w
    dist = cv2.distanceTransform((count == 0).astype(np.uint8), cv2.DIST_L2, 5) if here else np.full(im.shape, 1e9, np.float32)
    n = dict(papyrus=int(pap.sum()), reached=int(((dist <= near) & (pap > 0)).sum()), line=0, on=0, close=0)
    parts = []
    for name, lines, w, box in here:
        off = w & beside[box]
        rest = (count[box] - w) > 0
        double = w & (cv2.distanceTransform((~rest).astype(np.uint8), cv2.DIST_L2, 5) < close) if rest.any() else np.zeros_like(w)
        n['line'] += int(w.sum())
        n['on'] += int(w.sum() - off.sum())
        n['close'] += int(double.sum())
        parts.append((name, lines, box, off, double))
    return n, parts


def shares(n):
    return dict(reached=n['reached'] / max(n['papyrus'], 1), on_papyrus=n['on'] / max(n['line'], 1), close=n['close'] / max(n['line'], 1))


def measure(sheets, planes, info):
    with ThreadPoolExecutor() as pool:
        each = list(pool.map(lambda p: one_plane(sheets, p[0], p[1], info, p[2])[0], planes))
    return shares({k: sum(n[k] for n in each) for k in each[0]})


def nodes(q, ok):
    """nodes of a sheet about 32 voxels apart with the direction across the sheet there"""
    gap = np.linalg.norm(np.diff(q, axis=1), axis=-1)[ok[:, 1:] & ok[:, :-1]]
    step = max(1, int(round(32 / max(1, np.median(gap))))) if len(gap) else 1
    g = np.where(ok[..., None], q, np.nan)[::step, ::step]
    if min(g.shape[:2]) < 3:
        return np.zeros((0, 3), np.float32), np.zeros((0, 3), np.float32)
    n = np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1))
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    w = np.isfinite(n).all(-1) & np.isfinite(g).all(-1)
    return g[w], n[w]


def judge(sheets, pieces, least_cm2, um):
    """how much of the surface of other people's sheets (LEAST cm2 and more) lies on a sheet of the set, and how much of that on one and the same"""
    pts = [nodes(q, ok) for _, q, ok in sheets]
    pos, across = np.concatenate([p for p, _ in pts]), np.concatenate([n for _, n in pts])
    number, tree = np.concatenate([np.full(len(p), i) for i, (p, _) in enumerate(pts)]), cKDTree(pos)
    on = one = every = 0
    for _, q, ok in pieces:
        if area_cm2(q, ok, um) < least_cm2:
            continue
        gap = np.linalg.norm(np.diff(q, axis=1), axis=-1)[ok[:, 1:] & ok[:, :-1]]
        step = max(1, int(round(32 / max(1, np.median(gap)))))
        p = q[::step, ::step][ok[::step, ::step]]
        far, i = tree.query(p, k=6, distance_upper_bound=60, workers=-1)
        there = np.isfinite(far)
        i = np.where(there, i, 0)
        d = np.where(there, np.abs(((p[:, None] - pos[i]) * across[i]).sum(-1)), np.inf)
        k = d.argmin(1)
        r = np.arange(len(p))
        t = number[i[r, k]][d[r, k] < 5]
        every += len(p)
        if len(t) >= 20:
            on += len(t)
            one += np.unique(t, return_counts=True)[1].max()
    return dict(on_a_sheet=on / max(every, 1), of_these_on_one=one / max(on, 1))


def fetch(block, info):
    """the planes of a block that do not come with the repository: one archive, checked by its sha256, unpacked beside the others"""
    a = info['archive']
    print(f'fetching the planes of {block}, {a["mb"]} MB, {a["url"]}', flush=True)
    f = HERE / 'planes' / f'{block}.zip.part'
    h = hashlib.sha256()
    with urllib.request.urlopen(a['url']) as r, f.open('wb') as o:
        while b := r.read(1 << 20):
            o.write(b)
            h.update(b)
    if h.hexdigest() != a['sha256']:
        f.unlink()
        raise SystemExit('the archive arrived damaged, please run the script again')
    with zipfile.ZipFile(f) as z:
        for n in z.namelist():
            if n.startswith(block) and n.endswith('.png') and '/' not in n:
                (HERE / 'planes' / n).write_bytes(z.read(n))
    f.unlink()


def again(call, tries=6):
    """The server drops a connection now and then, so the same call goes out again after a short wait."""
    for t in range(tries):
        try:
            return call()
        except Exception:
            if t == tries - 1:
                raise
            time.sleep(3 * (t + 1))


def read_planes(block, info, check):
    out = []
    if check:
        import aiohttp
        import vc_delta3d  # the scans are packed with this codec, pip install zarr vc-delta3d fsspec aiohttp
        import zarr
        quiet = aiohttp.ClientTimeout(total=None, sock_connect=30, sock_read=60)  # a silent line is given up, a slow one is not
        v = again(lambda: zarr.open(info['volume'], mode='r', storage_options={'client_kwargs': {'timeout': quiet}})['0'])
    if not all((HERE / 'planes' / f'{block}_z{z:05d}{k}.png').exists() for z in info['planes'] for k in ('', '_block')):
        fetch(block, info)
    for z in info['planes']:
        im = cv2.imread(str(HERE / 'planes' / f'{block}_z{z:05d}.png'), 0)
        if check:
            y, x = info['corner']
            same = np.array_equal(again(lambda z=z: np.asarray(v[z, y:y + im.shape[0], x:x + im.shape[1]])), im)
            print(f'plane {z}: {"same as the public volume" if same else "NOT the public volume"}')
        out.append((z, im, cv2.imread(str(HERE / 'planes' / f'{block}_z{z:05d}_block.png'), 0)))
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('block')
    ap.add_argument('sets', nargs='+', help='name=folder[,folder]')
    ap.add_argument('--judge', nargs='*', default=[], help='name=folder of sheets traced by somebody else')
    ap.add_argument('--least', type=float, default=2, help='smallest judge sheet in cm2')
    ap.add_argument('--check', action='store_true', help='compare the planes with the public volume (needs zarr and a network)')
    ap.add_argument('--out', type=Path, help='also write the numbers as JSON')
    a = ap.parse_args()
    info = json.loads((HERE / 'planes' / 'planes.json').read_text())[a.block]
    planes = read_planes(a.block, info, a.check)
    judges = {j.split('=', 1)[0]: load_set(j.split('=', 1)[1], info.get('earlier')) for j in a.judge}
    res = {}
    for s in a.sets:
        name, folders = s.split('=', 1)
        sheets = load_set(folders, info.get('earlier'))
        r = dict(sheets=len(sheets), cm2=sum(area_cm2(q, ok, info['voxel_um']) for _, q, ok in sheets), **measure(sheets, planes, info))
        r['judges'] = {n: judge(sheets, p, a.least, info['voxel_um']) for n, p in judges.items()}
        res[name] = r
    rows = [('sheets', lambda r: f'{r["sheets"]}'), ('surface', lambda r: f'{r["cm2"]:.0f} cm2'), ('papyrus reached', lambda r: f'{100 * r["reached"]:.1f} percent'),
            ('surface on papyrus', lambda r: f'{100 * r["on_papyrus"]:.1f} percent'), ('closer than 0.05 mm', lambda r: f'{100 * r["close"]:.1f} percent')]
    for n in judges:
        rows.append((f'{n}: on a sheet, of that on one', lambda r, n=n: f'{100 * r["judges"][n]["on_a_sheet"]:.0f}, {100 * r["judges"][n]["of_these_on_one"]:.0f} percent'))
    print(f'\n| {a.block} | ' + ' | '.join(res) + ' |\n|---|' + '---|' * len(res))
    for label, f in rows:
        print(f'| {label} | ' + ' | '.join(f(r) for r in res.values()) + ' |')
    if a.out:
        a.out.write_text(json.dumps(res, indent=1))
