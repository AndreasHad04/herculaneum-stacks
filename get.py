"""get.py                  lists the blocks and how big they are
get.py SAMPLE ...       fetches blocks from the release page, checks them and unpacks them here:
                        layers, second pieces, masks, pictures and ink of every sheet
get.py SAMPLE --vc3d    the same layers as a VC3D project, open SAMPLE_vc3d/SAMPLE.vcproj
get.py SAMPLE --new-scan  only the meshes, in the finer scan of 30 December, into SAMPLE_new_scan"""
import argparse
import hashlib
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def fetch(url, want):
    """one archive of the release, checked by its sha256"""
    name = url.rsplit('/', 1)[1]
    part = HERE / (name + '.part')
    h, n = hashlib.sha256(), 0
    with urllib.request.urlopen(url, timeout=60) as r, part.open('wb') as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
            h.update(b)
            n += len(b)
            print(f'\r{name}  {n / 1e6:,.0f} of {want["bytes"] / 1e6:,.0f} MB', end='', flush=True)
    print()
    if h.hexdigest() != want['sha256']:
        part.unlink()
        sys.exit(f'{name} did not arrive whole, please start again')
    return part


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('sample', nargs='*')
    ap.add_argument('--vc3d', action='store_true')
    ap.add_argument('--new-scan', action='store_true')
    a = ap.parse_args()
    d = json.loads((HERE / 'blocks.json').read_text())
    blocks, kind = d['blocks'], 'vc3d' if a.vc3d else 'layers'
    if not a.sample:
        for s, b in blocks.items():
            print(f'{s:22} {b["count"]:4} layers  {b["cm2"]:7,.0f} cm2  {b["layers"]["bytes"] / 1e6:5,.0f} MB')
        return
    for s in a.sample:
        if s not in blocks:
            sys.exit(f'no block {s}, there are: {", ".join(blocks)}')
        n = blocks[s].get('new_scan')
        if a.new_scan and not n:
            sys.exit(f'{s} has no finer scan')
        out = HERE / f'{s}_new_scan' if a.new_scan else HERE / f'{s}_vc3d' if a.vc3d else HERE
        part = fetch(n['url'], n) if a.new_scan else fetch(f'{d["url"]}{s}_{kind}.zip', blocks[s][kind])
        with zipfile.ZipFile(part) as z:
            bad = [n for n in z.namelist() if n.startswith('/') or '..' in Path(n).parts]
            if bad:
                sys.exit(f'odd names in the archive: {bad[:3]}')
            z.extractall(out)
        part.unlink()
        print('unpacked', out if a.vc3d else out / s)


if __name__ == '__main__':
    main()
