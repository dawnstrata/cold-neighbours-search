"""Extra epochs for candidates not known to SIMBAD: 2MASS PSC (epoch ~1998-2001) and Gaia DR3 (2016.0), both via
IRSA, searched on the CatWISE track (forward) and on the time-reversed track (control), plus Gaia at the CatWISE
position itself (a stationary Gaia star there with a small proper motion means a blend or a reddened background
star). Writes results/track_check.csv.

  .venv/bin/python src/track_check.py
"""
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import tap  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cone(tab, cols, ra, de, rad):
    t = tap.query(f"SELECT {cols} FROM {tab} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{rad / 3600}))=1", tap.IRSA)
    return list(csv.DictReader(t.strip().split('\n')))


def main():
    out = []
    for c in csv.DictReader(open(os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), 'candidates.csv'))):
        if c['status'].startswith('known'):
            continue
        ra0, de0, px, py = (float(c[k]) for k in ('ra_pm', 'dec_pm', 'pmra', 'pmdec'))
        at = lambda t: (ra0 + px * t / 3600 / np.cos(np.radians(de0)), de0 + py * t / 3600)
        res = dict(source_name=c['source_name'], status=c['status'])
        for key, tab, cols, t, rad in (
                ('tmass', 'fp_psc', 'designation,ra,dec,j_m,h_m,k_m,ph_qual,jdate', None, 2.0),
                ('gaia', 'gaia_dr3_source', 'source_id,ra,dec,phot_g_mean_mag,bp_rp,pmra,pmdec,parallax,parallax_error', 0.595, 1.5)):
            for sgn, lab in ((1, 'fwd'), (-1, 'rev')):
                if key == 'tmass':   # 2MASS epochs vary by field: use 2000.0 for the cone, then the true jdate for the offset
                    t = -15.4
                ra, de = at(sgn * t)
                rows = cone(tab, cols, ra, de, rad + (3.0 if key == 'tmass' else 0))
                txt = []
                for r in rows:
                    tt = sgn * ((float(r['jdate']) - 2457170.5) / 365.25 if key == 'tmass' else t)
                    xr, xd = at(tt)
                    d = np.hypot((float(r['ra']) - xr) * np.cos(np.radians(xd)), float(r['dec']) - xd) * 3600
                    if d < rad:
                        txt.append(f"{r['designation' if key == 'tmass' else 'source_id']} d={d:.1f}\" " + (
                            f"J={r['j_m']} H={r['h_m']} K={r['k_m']}" if key == 'tmass' else
                            f"G={float(r['phot_g_mean_mag']):.1f} pm=({r['pmra'][:6]},{r['pmdec'][:6]}) plx={r['parallax'][:5]}"))
                res[f'{key}_{lab}'] = '; '.join(txt)
        g = cone('gaia_dr3_source', 'source_id,phot_g_mean_mag,pmra,pmdec,parallax', ra0, de0, 1.5)
        res['gaia_at_catwise_pos'] = '; '.join(f"G={float(r['phot_g_mean_mag']):.1f} pm=({r['pmra'][:6]},{r['pmdec'][:6]})" for r in g)
        out.append(res)
        print(res, flush=True)
    with open(os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), 'track_check.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(out[0].keys())); w.writeheader(); w.writerows(out)


if __name__ == '__main__':
    main()
