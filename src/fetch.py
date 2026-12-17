"""Stream CatWISE2020 (Marocco et al. 2021; IRSA table catwise_2020) for fast-moving, red (W1-W2 > 1) sources --
the signature of nearby T and Y brown dwarfs -- tile by tile, storing only the few rows that pass.

Tiles: HEALPix nside 8 (53.7 deg^2) nested ICRS pixels whose centre has |b| < MAXB + 4 deg; rows are later cut to the
requested |b|. Server-side cuts (deliberately loose; tighter cuts are made in candidates.py):
    W1-W2 > 1.0, total motion > 0.2 "/yr, motion S/N > 4, W2 S/N > 8.
One CSV per tile in data/tiles/ (few kB each).

  .venv/bin/python src/fetch.py --maxb 10
"""
import argparse
import os
import time

import numpy as np
import requests
from astropy_healpix import HEALPix
import astropy.units as u
from astropy.coordinates import SkyCoord

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILES = os.path.join(ROOT, 'data', 'tiles')
HP = HEALPix(nside=8, order='nested', frame='icrs')
TAP = 'https://irsa.ipac.caltech.edu/TAP/sync'
COLS = ('source_name,ra_pm,dec_pm,meanobsmjd,pmra,pmdec,sigpmra,sigpmdec,w1mpro_pm,w1sigmpro_pm,w2mpro_pm,w2sigmpro_pm,'
        'w1snr_pm,w2snr_pm,par_pm,par_pmsig,par_stat,par_sigma,ab_flags,cc_flags,n_aw,dist_cc,nb,na,chi2pmra,chi2pmdec,'
        'pmcode,glon,glat')
CUTS = ('w1mpro_pm - w2mpro_pm > 1.0 AND pmra*pmra + pmdec*pmdec > 0.04 AND '
        'pmra*pmra + pmdec*pmdec > 16*(sigpmra*sigpmra + sigpmdec*sigpmdec) AND w2snr_pm > 8')


def tile_query(p):
    c = HP.boundaries_skycoord(p, step=4)[0]
    poly = ','.join(f'{r:.5f},{d:.5f}' for r, d in zip(c.ra.deg, c.dec.deg))
    return f"SELECT {COLS} FROM catwise_2020 WHERE CONTAINS(POINT('ICRS',ra,dec),POLYGON('ICRS',{poly}))=1 AND {CUTS}"


def run(p):
    out = os.path.join(TILES, f'{p}.csv')
    if os.path.exists(out):
        return None
    q = tile_query(p)
    for k in range(5):
        try:
            r = requests.post(TAP, data={'QUERY': q, 'FORMAT': 'csv'}, timeout=1800)
            if r.status_code == 200 and r.text.startswith('source_name'):
                open(out + '.tmp', 'w').write(r.text)
                os.replace(out + '.tmp', out)
                return r.text.count('\n') - 1
            err = f'{r.status_code} {r.text[:120]!r}'
        except requests.RequestException as e:
            err = repr(e)[:150]
        time.sleep(30 * (k + 1))
    raise RuntimeError(err)


def tiles(maxb):
    c = HP.healpix_to_skycoord(np.arange(HP.npix)).galactic
    return [int(p) for p in np.where(np.abs(c.b.deg) < maxb + 4)[0]]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--maxb', type=float, default=10)
    ap.add_argument('--pix', type=int, nargs='*')
    ap.add_argument('--all', action='store_true', help='every nside-8 pixel on the sky (already-fetched ones are skipped)')
    a = ap.parse_args()
    os.makedirs(TILES, exist_ok=True)
    todo = a.pix or (list(range(HP.npix)) if a.all else tiles(a.maxb))
    print(f'{len(todo)} tiles', flush=True)
    t0 = time.time()
    for i, p in enumerate(todo):
        t = time.time()
        try:
            n = run(p)
            print(f'[{i + 1}/{len(todo)}] pix {p}: {n if n is not None else "cached"} rows, {time.time() - t:.0f}s', flush=True)
        except Exception as e:
            print(f'[{i + 1}/{len(todo)}] pix {p} FAILED {e}', flush=True)
    print(f'done in {(time.time() - t0) / 3600:.2f} h', flush=True)
