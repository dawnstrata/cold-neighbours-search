"""Third-epoch check with Pan-STARRS1 DR2 (MAST; 2010-2014, Chambers et al. 2016): for each candidate, PS1 'mean'
objects within 40" are compared with the candidate's CatWISE track at each object's mean epoch, forward in time
and time-reversed (control). A fast mover is split by PS1 into several few-detection objects, so each object is
tested at its own epoch. Writes results/ps1_track.csv.

  .venv/bin/python src/ps1_track.py results/candidates.csv
"""
import csv
import io
import os
import sys
import time

import numpy as np
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = 'https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv'
COLS = '[objName,raMean,decMean,epochMean,nDetections,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,yMeanPSFMag]'


def ps1(ra, dec, rad):
    for k in range(5):
        try:
            r = requests.get(API, params={'ra': ra, 'dec': dec, 'radius': rad, 'nDetections.gte': 1, 'columns': COLS}, timeout=300)
            if r.status_code == 200 and r.text.startswith('objName'):
                return list(csv.DictReader(io.StringIO(r.text)))
        except requests.RequestException:
            pass
        time.sleep(20 * (k + 1))
    return None


def main(path):
    out = []
    for c in csv.DictReader(open(path)):
        ra0, de0, px, py = (float(c[k]) for k in ('ra_pm', 'dec_pm', 'pmra', 'pmdec'))
        rows = ps1(ra0 - px * 3 / 3600 / np.cos(np.radians(de0)), de0 - py * 3 / 3600, 40 / 3600)
        res = dict(source_name=c['source_name'], status=c['status'], fwd='', rev='', n_ps1=len(rows) if rows else -1)
        for r in rows or []:
            t = (float(r['epochMean']) - 57170) / 365.25
            for sgn, key in ((1, 'fwd'), (-1, 'rev')):
                x = ra0 + sgn * px * t / 3600 / np.cos(np.radians(de0)); y = de0 + sgn * py * t / 3600
                d = np.hypot((float(r['raMean']) - x) * np.cos(np.radians(de0)), float(r['decMean']) - y) * 3600
                if d < 1.5:
                    mags = '/'.join(('-' if r[b].startswith('-999') else f'{float(r[b]):.1f}') for b in
                                    ('gMeanPSFMag', 'rMeanPSFMag', 'iMeanPSFMag', 'zMeanPSFMag', 'yMeanPSFMag'))
                    res[key] += f"{r['objName']} (t={t:+.1f}y sep={d:.1f}\" n={r['nDetections']} grizy={mags}); "
        out.append(res)
        print(res['source_name'], res['status'], '| fwd:', res['fwd'] or '-', '| rev:', res['rev'] or '-', flush=True)
    with open(os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), 'ps1_track.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(out[0].keys())); w.writeheader(); w.writerows(out)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), 'candidates.csv'))
