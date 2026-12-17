"""Common-proper-motion companions in Gaia DR3 for the candidates (and, as a control, for the same candidates with
their motion reversed). A wide companion with a Gaia parallax would confirm the motion and give the distance.

Search radius: 10,000 au projected at the photometric distance (min 60", max 900"). A Gaia star matches if its
proper motion is within max(3 sigma_CatWISE, 15%) of the candidate's. Writes results/cpm.csv.

  .venv/bin/python src/cpm.py
"""
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import tap  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(path=os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), 'candidates.csv')):
    out = []
    for c in csv.DictReader(open(path)):
        if c['status'].startswith('known'):
            continue
        ra, de = float(c['ra_pm']), float(c['dec_pm'])
        pa, pd = float(c['pmra']) * 1000, float(c['pmdec']) * 1000
        sig = max(3 * 1000 * np.hypot(float(c['sigpmra']), float(c['sigpmdec'])) / np.sqrt(2), 0.15 * np.hypot(pa, pd))
        rad = float(np.clip(1e4 / float(c['d_phot_pc']), 60, 900))
        row = dict(source_name=c['source_name'], radius_as=round(rad), pm_tol_mas=round(sig))
        for sgn, key in ((1, 'cpm'), (-1, 'cpm_reversed_control')):
            q = (f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, pmra, pmdec, parallax, parallax_error FROM gaia_dr3_source "
                 f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{rad / 3600}))=1 "
                 f"AND pmra BETWEEN {sgn * pa - sig} AND {sgn * pa + sig} AND pmdec BETWEEN {sgn * pd - sig} AND {sgn * pd + sig}")
            rows = list(csv.DictReader(tap.query(q, tap.IRSA).strip().split('\n')))
            rows = [r for r in rows if np.hypot(float(r['pmra']) - sgn * pa, float(r['pmdec']) - sgn * pd) < sig]
            row[key] = '; '.join(f"{r['source_id']} G={float(r['phot_g_mean_mag']):.1f} plx={r['parallax'][:6]}+-{r['parallax_error'][:4]} "
                                 f"pm=({float(r['pmra']):.0f},{float(r['pmdec']):.0f})" for r in rows)
        out.append(row)
        print(row, flush=True)
    with open(os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), 'cpm.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(out[0].keys())); w.writeheader(); w.writerows(out)


if __name__ == '__main__':
    main()
