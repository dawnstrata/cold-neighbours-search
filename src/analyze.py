"""Summary of the plane search: blind recovery of known T/Y dwarfs, confirmed-vs-control counts, candidate table,
and a figure. Known dwarfs are used only here, after the selection, never to tune it.

  .venv/bin/python src/analyze.py
"""
import csv
import glob
import json
import os

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from astropy_healpix import HEALPix
from astropy.coordinates import SkyCoord
import astropy.units as u

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, os.environ.get('CNS_RES', 'results'))
HP = HEALPix(nside=8, order='nested', frame='icrs')
MAXB = float(os.environ.get('CNS_MAXB', 10.0))
MINB = float(os.environ.get('CNS_MINB', 0.0))


def footprint(done):
    """Area (deg2) of the streamed nside-8 pixels with MINB <= |b| < MAXB, and of the whole band, via nside-128 children."""
    fine = HEALPix(nside=128, order='nested', frame='icrs')
    b = np.abs(fine.healpix_to_skycoord(np.arange(fine.npix)).galactic.b.deg)
    inb = (b >= MINB) & (b < MAXB)
    parent = np.arange(fine.npix) // 256
    a = fine.pixel_area.to(u.deg ** 2).value
    return round(a * np.sum(inb & np.isin(parent, list(done))), 0), round(a * np.sum(inb), 0)


def f(r, k):
    try:
        return float(r[k])
    except (ValueError, TypeError, KeyError):
        return np.nan


def main():
    done = {int(os.path.basename(p)[:-4]) for p in glob.glob(os.path.join(ROOT, 'data', 'tiles', '*.csv'))}
    allc = list(csv.DictReader(open(os.path.join(RES, 'candidates_all.csv'))))
    byname = {r['source_name']: r for r in allc}
    conf = list(csv.DictReader(open(os.path.join(RES, 'candidates.csv'))))
    ctrl = list(csv.DictReader(open(os.path.join(RES, 'control_hits.csv'))))
    known = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'known_catwise.csv'))))
    # known T/Y dwarfs inside the searched footprint
    ink = []
    for r in known:
        if f(r, 'sptn') < 20:
            continue
        c = SkyCoord(f(r, 'ra') * u.deg, f(r, 'dec') * u.deg)
        if MINB <= abs(c.galactic.b.deg) < MAXB and int(HP.skycoord_to_healpix(c)) in done:
            ink.append(r)
    rec = []
    for r in ink:
        cw = r['cw_source_name']
        stage = 'no CatWISE match' if not cw else (
            'confirmed' if cw in byname and byname[cw]['confirmed'] == 'True' else
            'passed cuts, no AllWISE confirmation' if cw in byname else 'failed cuts')
        w2 = f(r, 'cw_w2mpro_pm')
        rec.append(dict(name=r['name'], spt=r['spt'], plx=r['plx'], w2=w2,
                        w1w2=f(r, 'cw_w1mpro_pm') - w2, mu=np.hypot(f(r, 'cw_pmra'), f(r, 'cw_pmdec')), stage=stage))
    with open(os.path.join(RES, 'known_recovery.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(rec[0].keys()) if rec else ['name']); w.writeheader(); w.writerows(rec)
    # the selection's target population: within reach of AllWISE (W2 < 15.6) and moving > 0.3"/yr
    tgt = [r for r in rec if r['w2'] < 15.6 and r['mu'] > 0.3 and r['w1w2'] > 1.0]
    area, band = footprint(done)
    summ = dict(b_range=[MINB, MAXB], tiles_done=len(done), area_deg2=area, band_area_deg2=band,
                rows_streamed=sum(1 for _ in allc) and None,
                n_quality=len(allc), n_confirmed=len(conf), n_control=len(ctrl),
                n_new=sum(r['status'] == 'not in SIMBAD' for r in conf),
                n_new_control=sum(r['status'] == 'not in SIMBAD' for r in ctrl),
                known_TY_in_footprint=len(rec),
                known_recovery_by_stage={s: sum(r['stage'] == s for r in rec) for s in sorted({r['stage'] for r in rec})},
                known_target_population=len(tgt),
                known_target_confirmed=sum(r['stage'] == 'confirmed' for r in tgt))
    summ.pop('rows_streamed')
    json.dump(summ, open(os.path.join(RES, 'summary.json'), 'w'), indent=1)
    print(json.dumps(summ, indent=1))
    for r in tgt:
        print(f"  {r['name']:32s} {r['spt']:8s} W2={r['w2']:.2f} W1-W2={r['w1w2']:.2f} mu={r['mu']:.2f} -> {r['stage']}")

    # figure: colour vs motion for everything passing cuts, confirmed, control, known
    fig, ax = plt.subplots(1, 2, figsize=(12, 5))
    c = np.array([f(r, 'w1w2') for r in allc]); m = np.array([f(r, 'mu') for r in allc])
    ax[0].scatter(c, m, s=3, c='0.75', label=f'pass quality cuts ({len(allc)})')
    for rows, col, mk, lab in ((ctrl, 'tab:orange', 'x', 'time-reversed control hits'),
                               (conf, 'tab:blue', 'o', 'AllWISE-confirmed movers')):
        ax[0].scatter([f(r, 'w1w2') for r in rows], [f(r, 'mu') for r in rows], s=40, c=col, marker=mk, label=f'{lab} ({len(rows)})')
    for r in conf:
        if r['status'] == 'not in SIMBAD':
            ax[0].annotate(r['source_name'][:5] + r['source_name'][10:15], (f(r, 'w1w2'), f(r, 'mu')), fontsize=7)
    ax[0].set_yscale('log'); ax[0].set_xlabel('W1 - W2 (CatWISE)'); ax[0].set_ylabel('total motion ("/yr)')
    ax[0].legend(fontsize=8); ax[0].set_title(f'{MINB:g}° <= |b| < {MAXB:g}°: candidates')
    st = sorted({r['stage'] for r in rec})
    cols = dict(zip(st, ['tab:green', 'tab:red', 'tab:purple', '0.5']))
    for s_ in st:
        rr = [r for r in rec if r['stage'] == s_]
        ax[1].scatter([r['w2'] for r in rr], [r['mu'] for r in rr], s=18, c=cols[s_], label=f'{s_} ({len(rr)})')
    ax[1].axvline(15.6, ls=':', c='k'); ax[1].axhline(0.3, ls=':', c='k')
    ax[1].set_yscale('log'); ax[1].set_xlabel('W2'); ax[1].set_ylabel('motion ("/yr)')
    ax[1].set_title('known T/Y dwarfs in the searched area (blind recovery)'); ax[1].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(RES, 'summary.png'), dpi=120)


if __name__ == '__main__':
    main()
