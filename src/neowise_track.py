"""Third, independent epoch test: refit each mover's motion from NEOWISE-R single-exposure detections (2014-2024).

For every source in <RES>/candidates.csv with status 'not in SIMBAD' (and every control hit), pull the NEOWISE
single-exposure detections within 15" + 9 yr of motion, keep W2 S/N >= 3, and fit a straight-line track with
iterative 4" clipping around it. A real mover returns a NEOWISE motion consistent with CatWISE; a chance two-epoch
confirmation of a stationary source returns ~0. The control hits are run the same way.

Output: <RES>/neowise_track.csv
"""
import csv, io, os, sys, time
import numpy as np
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, os.environ.get('CNS_RES', 'results'))
TAP = 'https://irsa.ipac.caltech.edu/TAP/sync'
T0 = 2015.9


def query(ra, de, r_deg):
    q = ("SELECT ra,dec,mjd,w2mpro,w2snr FROM neowiser_p1bs_psd WHERE "
         f"CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{r_deg}))=1")
    for k in range(3):
        try:
            r = requests.get(TAP, params=dict(QUERY=q, FORMAT='csv'), timeout=300)
            if r.ok and r.text.startswith('ra'):
                return list(csv.DictReader(io.StringIO(r.text)))
        except requests.RequestException:
            pass
        time.sleep(5 * (k + 1))
    return None


def fit(rows, ra0, de0, pmra, pmdec):
    d = np.array([[float(x['ra']), float(x['dec']), float(x['mjd']), float(x['w2snr'] or 0)] for x in rows])
    if len(d) == 0:
        return None
    yr = 2000 + (d[:, 2] - 51544.5) / 365.25
    x = (d[:, 0] - ra0) * np.cos(np.radians(de0)) * 3600
    y = (d[:, 1] - de0) * 3600
    # start from the CatWISE track, then let the data move it
    cx = np.array([0.0, pmra]); cy = np.array([0.0, pmdec])
    good = d[:, 3] >= 3
    m = good
    for _ in range(4):
        r = np.hypot(x - (cx[0] + cx[1] * (yr - T0)), y - (cy[0] + cy[1] * (yr - T0)))
        m = good & (r < 4)
        if m.sum() < 6 or np.ptp(yr[m]) < 3:
            return dict(n=int(m.sum()))
        A = np.vstack([np.ones(m.sum()), yr[m] - T0]).T
        cx = np.linalg.lstsq(A, x[m], rcond=None)[0]; cy = np.linalg.lstsq(A, y[m], rcond=None)[0]
    C = np.linalg.inv(A.T @ A)
    sx = np.std(x[m] - A @ cx, ddof=2); sy = np.std(y[m] - A @ cy, ddof=2)
    return dict(n=int(m.sum()), span=float(np.ptp(yr[m])), nw_pmra=float(cx[1]), nw_pmdec=float(cy[1]),
                e_pmra=float(sx * np.sqrt(C[1, 1])), e_pmdec=float(sy * np.sqrt(C[1, 1])))


def main():
    todo = [(r, 'forward') for r in csv.DictReader(open(os.path.join(RES, 'candidates.csv')))
            if r['status'] == 'not in SIMBAD' and r['confirmed'] == 'True']
    todo += [(r, 'control') for r in csv.DictReader(open(os.path.join(RES, 'control_hits.csv')))]
    bdl = os.path.join(RES, 'bd_lists.csv')       # skip movers already in a published discovery table
    if os.path.exists(bdl):
        pub = {b['source_name'] for b in csv.DictReader(open(bdl)) if b['bd_lists'] and b['bd_lists'] != 'query failed'}
        todo = [(r, k) for r, k in todo if r['source_name'] not in pub]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex:
        out = list(ex.map(lambda t: one(*t), todo))
    keys = ['source_name', 'kind', 'w1w2', 'cw_pmra', 'cw_pmdec', 'n', 'span', 'nw_pmra', 'nw_pmdec', 'e_pmra',
            'e_pmdec', 'nw_mu_sig', 'diff_sig', 'verdict']
    with open(os.path.join(RES, 'neowise_track.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, keys, extrasaction='ignore'); w.writeheader(); w.writerows(out)
    for kind in ('forward', 'control'):
        v = [o['verdict'] for o in out if o['kind'] == kind]
        print(kind, {k: v.count(k) for k in sorted(set(v))})


def one(r, kind):
    if True:
        ra, de, pa, pd_ = (float(r[k]) for k in ('ra_pm', 'dec_pm', 'pmra', 'pmdec'))
        mu = np.hypot(pa, pd_)
        rows = query(ra, de, (15 + 9 * mu) / 3600)
        f = fit(rows, ra, de, pa, pd_) if rows is not None else None
        o = dict(source_name=r['source_name'], kind=kind, w1w2=r['w1w2'], cw_pmra=pa, cw_pmdec=pd_)
        if f is None:
            o['verdict'] = 'query failed' if rows is None else 'no detections'
        elif 'nw_pmra' not in f:
            o.update(f); o['verdict'] = 'too few detections'
        else:
            o.update(f)
            e = np.hypot(f['e_pmra'], f['e_pmdec'])
            mu_nw = np.hypot(f['nw_pmra'], f['nw_pmdec'])
            diff = np.hypot(f['nw_pmra'] - pa, f['nw_pmdec'] - pd_)
            o['nw_mu_sig'] = mu_nw / max(e, 1e-3)
            o['diff_sig'] = diff / max(e, 1e-3)
            o['verdict'] = ('moves, agrees' if o['nw_mu_sig'] > 3 and o['diff_sig'] < 3 else
                            'moves, disagrees' if o['nw_mu_sig'] > 3 else 'no significant NEOWISE motion')
        print(kind, o['source_name'], o['w1w2'], o['verdict'],
              '' if 'nw_pmra' not in o else f"nw=({o['nw_pmra']:.2f},{o['nw_pmdec']:.2f})+-({o['e_pmra']:.2f},{o['e_pmdec']:.2f}) cw=({pa:.2f},{pd_:.2f}) n={o['n']}",
              flush=True)
        return o


def validate():
    """Efficiency check: 15 randomly chosen (seed 1) AllWISE-confirmed *known* UCDs as faint as the candidates
    (W2 > 14.8, motion < 1"/yr) are run through the same test. Writes <RES>/neowise_known_validation.csv."""
    import random
    from concurrent.futures import ThreadPoolExecutor
    rows = [r for r in csv.DictReader(open(os.path.join(RES, 'candidates.csv')))
            if r['confirmed'] == 'True' and r['status'].startswith('known UCD') and float(r['w2mpro_pm']) > 14.8 and float(r['mu']) < 1.0]
    random.seed(1); rows = random.sample(rows, min(15, len(rows)))
    with ThreadPoolExecutor(5) as ex:
        out = list(ex.map(lambda r: one(r, 'known'), rows))
    v = [o['verdict'] for o in out]; print({k: v.count(k) for k in set(v)})
    with open(os.path.join(RES, 'neowise_known_validation.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, ['source_name', 'kind', 'w1w2', 'cw_pmra', 'cw_pmdec', 'n', 'span', 'nw_pmra', 'nw_pmdec',
                                'e_pmra', 'e_pmdec', 'nw_mu_sig', 'diff_sig', 'verdict'], extrasaction='ignore')
        w.writeheader(); w.writerows(out)


if __name__ == '__main__':
    validate() if '--validate' in sys.argv else main()
