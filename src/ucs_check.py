"""Novelty check against the UltracoolSheet (Best, Dupuy, Liu et al.; v2.0, Zenodo record 15802304).

The UltracoolSheet lists ~4,000 ultracool dwarfs, including discoveries that SIMBAD and the VizieR tables in
bd_lists.py miss (e.g. Tinney et al. 2018). Download 'UltracoolSheet - Main - In Progress.csv' and save it as data/ucs/main_in_progress.csv.

Each mover with status 'not in SIMBAD' is matched to UCS entries within 20" of either its CatWISE position or its
back-propagated J2000 position (UCS positions are J2000 positions at varied epochs).
Output: <RES>/ucs_check.csv
"""
import csv, os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, os.environ.get('CNS_RES', 'results'))
UCS = os.path.join(ROOT, 'data', 'ucs', 'main_in_progress.csv')


def main():
    u = list(csv.DictReader(open(UCS, encoding='utf-8', errors='replace')))
    ura = np.array([float(x['ra_j2000_formula'] or 'nan') for x in u])
    ude = np.array([float(x['dec_j2000_formula'] or 'nan') for x in u])
    rows = [r for r in csv.DictReader(open(os.path.join(RES, 'candidates.csv'))) if r['status'] == 'not in SIMBAD']
    out = []
    for r in rows:
        ra, de = float(r['ra_pm']), float(r['dec_pm'])
        t = 2000.0 - 2015.87
        ra0 = ra + float(r['pmra']) * t / 3600 / np.cos(np.radians(de)); de0 = de + float(r['pmdec']) * t / 3600
        sep = np.nanmin([np.hypot((ura - a) * np.cos(np.radians(d)), ude - d) * 3600 for a, d in ((ra, de), (ra0, de0))], axis=0)
        i = int(np.nanargmin(sep))
        hit = sep[i] < 20
        out.append(dict(source_name=r['source_name'], ucs_name=u[i]['name'] if hit else '',
                        ucs_sep=round(float(sep[i]), 1) if hit else '', ucs_ref=u[i]['ref_discovery'] if hit else '',
                        ucs_spt=(u[i].get('spt_ir') or u[i].get('spt_opt') or '') if hit else ''))
        if hit:
            print(r['source_name'], '->', out[-1])
    with open(os.path.join(RES, 'ucs_check.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)
    print('in UltracoolSheet:', sum(bool(o['ucs_name']) for o in out), '/', len(out))


if __name__ == '__main__':
    main()
