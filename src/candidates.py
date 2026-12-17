"""Select nearby-brown-dwarf candidates from the streamed CatWISE tiles and test each one, blind, against an
independent earlier epoch: AllWISE (Cutri et al. 2014; mean epoch ~2010.5, built from different processing of
the first two years of WISE data).

For each candidate the CatWISE position (epoch 2015.405) is moved by its own CatWISE motion to the AllWISE epoch
    forward test:  p_back = p - mu * dt       (where a real mover was in 2010)
    control:       p_rev  = p + mu * dt       (the time-reversed position: nothing should be there more often
                                              than by chance)
and AllWISE is searched within R_MATCH for a source with |W2_AllWISE - W2_CatWISE| < 0.75 mag. A candidate is
'confirmed' if the forward position matches, the match is >0.5" closer to the moved position than to the CatWISE
position (motion resolved), AND no *different* AllWISE source of similar brightness sits at the CatWISE position
(a stationary blend would match everywhere). The control applies identical rules to the reversed position. The fraction of candidates that match at p_rev estimates
how many 'confirmations' are chance coincidences.

Cuts (applied here; the server cuts in fetch.py are looser):
    |b| < MAXB, ab_flags == '00', no upper-case (spurious) AllWISE cc_flag, nb <= 3 (the plane is crowded), motion S/N >= 6, W2 S/N >= 10,
    and 8 < W2 < 15.6 (AllWISE, W2 limit ~15.6-16, must see the source at the earlier epoch; W2 < 8 is saturated
    giants with spurious motions, and any T dwarf that bright would be within ~3 pc).
An AllWISE hit at the earlier/reversed position must itself carry no upper-case (spurious) cc_flag and red (W1-W2 > 0.8):
colour consistency between epochs rejects diffraction spikes and halos, which 'move' with the scan angle; and it
must not be dusty (W3 S/N > 5 with W2-W3 > 3).
An AllWISE hit counts only if CatWISE itself has no source of similar W2 at the AllWISE position (other than the
candidate): otherwise the AllWISE source is a different, stationary star.
Photometric distance from W2 and W1-W2 (fit to SIMBAD L5-Y dwarfs with parallaxes; scatter ~0.6-0.8 mag);
v_tan = 4.74 mu d.

  .venv/bin/python src/candidates.py
"""
import csv
import glob
import io
import os
import sys
import time

import numpy as np
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IRSA = 'https://irsa.ipac.caltech.edu/TAP/sync'
MAXB = float(os.environ.get('CNS_MAXB', 10.0))   # |b| range searched (env CNS_MINB/CNS_MAXB; default the plane)
MINB = float(os.environ.get('CNS_MINB', 0.0))
DT = (57170.0 - 55400.0) / 365.25   # CatWISE reference epoch minus AllWISE mean epoch (~4.85 yr)
R_MATCH = 3.0                       # arcsec (search radius; the accepted offset is set per source below)
MW2_POLY = [-0.1694, 1.6744, 10.3795]   # M_W2(W1-W2), from known.py calibration


def load_tiles():
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'tiles', '*.csv'))):
        rows += list(csv.DictReader(open(f)))
    seen, out = set(), []
    for r in rows:
        if r['source_name'] not in seen:
            seen.add(r['source_name']); out.append(r)
    return out


def num(rows, k):
    return np.array([float(r[k]) if r[k] not in ('', None) else np.nan for r in rows])


def cuts(rows):
    w1, w2 = num(rows, 'w1mpro_pm'), num(rows, 'w2mpro_pm')
    pm = np.hypot(num(rows, 'pmra'), num(rows, 'pmdec'))
    sig = np.hypot(num(rows, 'sigpmra'), num(rows, 'sigpmdec'))
    ab = np.array([r['ab_flags'] for r in rows]); cc = np.array([r['cc_flags'] for r in rows])
    spurious = np.array([any(ch in 'DPHO' for ch in x) for x in cc])   # upper case = flagged as spurious
    gb = np.abs(num(rows, 'glat'))
    m = ((gb < MAXB) & (gb >= MINB) & (ab == '00') & ~spurious & (num(rows, 'nb') <= 3)
         & (pm >= 6 * sig) & (num(rows, 'w2snr_pm') >= 10) & (w2 < 15.6) & (w2 > 8.0))
    return [r for r, k in zip(rows, m) if k]


def votable(pts):
    head = ('<?xml version="1.0"?><VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE>'
            '<TABLE name="t"><FIELD name="id" datatype="int"/><FIELD name="k" datatype="int"/>'
            '<FIELD name="ra" datatype="double"/><FIELD name="dec" datatype="double"/><DATA><TABLEDATA>')
    return head + ''.join(f'<TR><TD>{i}</TD><TD>{k}</TD><TD>{ra:.7f}</TD><TD>{de:.7f}</TD></TR>'
                          for i, k, ra, de in pts) + '</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>'


def allwise_test(cands):
    """k = 0: CatWISE position; 1: back-propagated (forward test); 2: time-reversed (control)."""
    pts = []
    for i, r in enumerate(cands):
        ra, de = float(r['ra_pm']), float(r['dec_pm'])
        dra = float(r['pmra']) * DT / 3600 / np.cos(np.radians(de)); dde = float(r['pmdec']) * DT / 3600
        pts += [(i, 0, ra, de), (i, 1, ra - dra, de - dde), (i, 2, ra + dra, de + dde)]
    hits = {}
    for k in range(0, len(pts), 3000):
        q = ("SELECT t.id, t.k, a.designation, a.ra, a.dec, a.w1mpro, a.w2mpro, a.w2snr, a.w3mpro, a.w3snr, a.cc_flags "
             "FROM TAP_UPLOAD.t AS t, allwise_p3as_psd AS a WHERE "
             f"CONTAINS(POINT('ICRS',a.ra,a.dec),CIRCLE('ICRS',t.ra,t.dec,{R_MATCH / 3600}))=1")
        for attempt in range(5):
            try:
                rr = requests.post(IRSA, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv',
                                               'UPLOAD': 't,param:t', 'QUERY': q},
                                   files={'t': ('t.xml', votable(pts[k:k + 3000]))}, timeout=1800)
                if rr.text.startswith('id'):
                    break
            except requests.RequestException:
                pass
            time.sleep(30 * (attempt + 1))
        else:
            raise RuntimeError('AllWISE upload query failed')
        for h in csv.DictReader(io.StringIO(rr.text)):
            hits.setdefault((int(h['id']), int(h['k'])), []).append(h)
    # is each AllWISE hit (at the back / reversed positions) itself a stationary CatWISE source?
    apts = [(n, 0, float(h['ra']), float(h['dec'])) for n, ((i, k), hs) in enumerate(sorted(hits.items())) if k > 0
            for h in hs[:1]]
    keyof = {n: ik for n, (ik, hs) in enumerate(sorted(hits.items()))}
    occupied = {}
    for k in range(0, len(apts), 3000):
        q = ("SELECT t.id, c.source_name, c.w2mpro_pm FROM TAP_UPLOAD.t AS t, catwise_2020 AS c WHERE "
             "CONTAINS(POINT('ICRS',c.ra,c.dec),CIRCLE('ICRS',t.ra,t.dec,0.000417))=1")
        rr = requests.post(IRSA, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'UPLOAD': 't,param:t',
                                       'QUERY': q}, files={'t': ('t.xml', votable(apts[k:k + 3000]))}, timeout=1800)
        if not rr.text.startswith('id'):
            raise RuntimeError('CatWISE occupancy query failed: ' + rr.text[:200])
        for h in csv.DictReader(io.StringIO(rr.text)):
            occupied.setdefault(keyof[int(h['id'])], []).append(h)
    for i, r in enumerate(cands):
        w2 = float(r['w2mpro_pm']); r['aw_w1w2'] = ''
        for k, name in ((0, 'aw_here'), (1, 'aw_back'), (2, 'aw_rev')):
            # positional tolerance: 3 sigma of (CatWISE motion error x dt) + AllWISE/CatWISE position errors
            tol = 3 * np.hypot(np.hypot(float(r['sigpmra']), float(r['sigpmdec'])) / np.sqrt(2) * DT, 0.35)
            ra0, de0 = pts[3 * i + k][2], pts[3 * i + k][3]
            sep = lambda h: np.hypot((float(h['ra']) - ra0) * np.cos(np.radians(de0)), float(h['dec']) - de0) * 3600
            # the earlier-epoch source must also look like a clean, red point source: AllWISE cc_flags '0000' and
            # W1-W2 > 0.8 (or no W1 measurement). A diffraction spike or halo 'moves' as the scan angle changes.
            # ... and not a dusty source: T/Y dwarfs have W2-W3 < ~2.5, so a W3 detection (S/N > 5) with W2-W3 > 3
            # means warm dust (YSO, AGB star, nebula) whose centroid can wander
            dusty = lambda h: bool(h['w3mpro']) and float(h['w3snr'] or 0) > 5 and float(h['w2mpro']) - float(h['w3mpro']) > 3.0
            clean = lambda h: (not any(ch in 'DPHO' for ch in h['cc_flags']) and not dusty(h) and
                               (not h['w1mpro'] or float(h['w1mpro']) - float(h['w2mpro']) > 0.8))
            hs = [h for h in hits.get((i, k), []) if h['w2mpro'] and abs(float(h['w2mpro']) - w2) < 0.75
                  and (k == 0 or (sep(h) < min(tol, R_MATCH) and clean(h)))]
            if k > 0:
                r[name + '_sep'] = round(min([sep(h) for h in hits.get((i, k), [])] or [np.nan]), 2)
                r[name + '_tol'] = round(tol, 2)
            if k > 0 and any(o['source_name'] != r['source_name'] and o['w2mpro_pm'] and
                             abs(float(o['w2mpro_pm']) - w2) < 0.75 for o in occupied.get((i, k), [])):
                hs = []
            r[name] = hs[0]['designation'] if hs else ''
            if k == 0:
                here = {h['designation'] for h in hs}
            elif hs:
                # the match must be measurably closer to the moved position than to the CatWISE position (motion
                # resolved), else it is just the source itself seen at either epoch
                ra_, de_ = pts[3 * i][2], pts[3 * i][3]
                d_here = np.hypot((float(hs[0]['ra']) - ra_) * np.cos(np.radians(de_)), float(hs[0]['dec']) - de_) * 3600
                r[name + '_resolved'] = bool(d_here - sep(hs[0]) > 0.5)
                # a *different* AllWISE source of similar brightness at the CatWISE position = stationary blend
                r[name + '_blend'] = bool(here - {hs[0]['designation']})
            if k == 1 and hs:
                r['aw_w1w2'] = (float(hs[0]['w1mpro']) - float(hs[0]['w2mpro'])) if hs[0]['w1mpro'] else ''
        ok = lambda nm: bool(r[nm]) and r.get(nm + '_resolved', False) and not r.get(nm + '_blend', True)
        r['confirmed'] = ok('aw_back')
        r['control_hit'] = ok('aw_rev')
        for nm in ('aw_back', 'aw_rev'):
            r.setdefault(nm + '_resolved', ''); r.setdefault(nm + '_blend', '')
    return cands


def physical(r):
    c = float(r['w1mpro_pm']) - float(r['w2mpro_pm'])
    mw2 = np.polyval(MW2_POLY, np.clip(c, 0.5, 3.8))
    d = 10 ** ((float(r['w2mpro_pm']) - mw2 + 5) / 5)
    mu = np.hypot(float(r['pmra']), float(r['pmdec']))
    r['w1w2'] = round(c, 3); r['mu'] = round(mu, 4); r['d_phot_pc'] = round(d, 1); r['vtan_kms'] = round(4.74 * mu * d, 1)
    return r


SWARM_R = 0.25      # deg
SWARM_MAX = 5       # more than this many other quality movers (> 0.5"/yr) within SWARM_R -> 'swarm'


def swarm(cands):
    """Moving nebulosity (light echoes, e.g. around Cas A; bright-rimmed clouds) produces many apparent movers
    in one place. Count other quality movers with mu > 0.5"/yr within SWARM_R; flag and exclude (both the
    confirmed list and the control) when there are more than SWARM_MAX."""
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    if not cands:
        return
    c = SkyCoord([float(r['ra_pm']) for r in cands] * u.deg, [float(r['dec_pm']) for r in cands] * u.deg)
    fast = np.array([r['mu'] > 0.5 for r in cands])
    for i, r in enumerate(cands):
        if r['confirmed'] or r['control_hit']:
            n = int(((c[i].separation(c).deg < SWARM_R) & fast).sum() - (1 if fast[i] else 0))
        else:
            n = -1
        r['swarm_n'] = n
        r['swarm'] = n > SWARM_MAX
        r['confirmed_raw'], r['control_raw'] = r['confirmed'], r['control_hit']
        r['confirmed'] = r['confirmed'] and not r['swarm']
        r['control_hit'] = r['control_hit'] and not r['swarm']


def main():
    rows = load_tiles()
    cands = [physical(r) for r in cuts(rows)]
    print(f'{len(rows)} streamed rows from {len(glob.glob(os.path.join(ROOT, "data", "tiles", "*.csv")))} tiles; '
          f'{len(cands)} pass quality cuts', flush=True)
    cands = allwise_test(cands)
    swarm(cands)
    nconf = sum(r['confirmed'] for r in cands); nctrl = sum(r['control_hit'] for r in cands)
    print(f'AllWISE at 2010 position: {nconf}; at time-reversed position (control): {nctrl} '
          f'(before the swarm veto: {sum(r["confirmed_raw"] for r in cands)} / {sum(r["control_raw"] for r in cands)})', flush=True)
    keys = list(cands[0].keys()) if cands else []
    os.makedirs(os.path.join(ROOT, os.environ.get('CNS_RES', 'results')), exist_ok=True)
    with open(os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), 'candidates_all.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, keys); w.writeheader(); w.writerows(cands)


if __name__ == '__main__':
    main()
