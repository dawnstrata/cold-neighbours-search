"""Novelty check for AllWISE-confirmed movers: anything in SIMBAD within R arcsec of the candidate's position at
any point of its track 1998-2016 (moved with its CatWISE motion), and any SIMBAD ultracool dwarf (data/simbad_ucd.csv) matched to
the same CatWISE source in known.py. Writes results/candidates.csv (confirmed movers only) and
results/control_hits.csv (time-reversed control hits), each with SIMBAD names, types and spectral types.

  .venv/bin/python src/novelty.py
"""
import csv
import io
import os
import sys

import numpy as np
import requests

sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = 15.0
SIMBAD = ['https://simbad.cfa.harvard.edu/simbad/sim-tap/sync', 'https://simbad.cds.unistra.fr/simbad/sim-tap/sync']


def votable(pts):
    # ids are not unique (two positions per candidate): TAP_UPLOAD rows only need the id column
    head = ('<?xml version="1.0"?><VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE>'
            '<TABLE name="t"><FIELD name="id" datatype="int"/><FIELD name="ra" datatype="double"/>'
            '<FIELD name="dec" datatype="double"/><DATA><TABLEDATA>')
    return head + ''.join(f'<TR><TD>{i}</TD><TD>{ra:.7f}</TD><TD>{de:.7f}</TD></TR>' for i, ra, de in pts) + \
        '</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>'


def simbad_near(rows):
    pts = []
    for i, r in enumerate(rows):
        ra, de = float(r['ra_pm']), float(r['dec_pm'])
        # SIMBAD positions are not always at epoch J2000 (often the discovery epoch: 2MASS ~1999, WISE ~2010, or later),
        # so search along the whole track 1998-2016, with steps short enough (<= 2 yr) that 15" cones overlap for
        # motions up to ~7"/yr
        mu = np.hypot(float(r['pmra']), float(r['pmdec']))
        n = max(2, int(np.ceil(18.0 * mu / R)) + 1)
        for dt in np.linspace(-17.4, 0.6, n):
            pts.append((i, ra + float(r['pmra']) * dt / 3600 / np.cos(np.radians(de)), de + float(r['pmdec']) * dt / 3600))
    q = ("SELECT t.id, b.main_id, b.otype, b.sp_type, b.ra, b.dec, b.pmra, b.pmdec FROM TAP_UPLOAD.t AS t, basic AS b "
         f"WHERE CONTAINS(POINT('ICRS',b.ra,b.dec),CIRCLE('ICRS',t.ra,t.dec,{R / 3600}))=1")
    for k in range(8):
        try:
            rr = requests.post(SIMBAD[k % 2], data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv',
                               'UPLOAD': 't,param:t', 'QUERY': q}, files={'t': ('t.xml', votable(pts))}, timeout=600)
            if rr.text.startswith('id'):
                break
        except requests.RequestException:
            pass
        import time; time.sleep(30 * (k + 1))
    else:
        raise RuntimeError('SIMBAD upload failed')
    out = {}
    for h in csv.DictReader(io.StringIO(rr.text)):
        i = int(h['id'])
        d = min(np.hypot((float(h['ra']) - p[1]) * np.cos(np.radians(p[2])), float(h['dec']) - p[2]) * 3600 for p in pts if p[0] == i)
        if any(h['main_id'] in s for s in out.get(i, [])):
            continue
        out.setdefault(i, []).append(f"{h['main_id']} [{h['otype']}{(' ' + h['sp_type']) if h['sp_type'] else ''}; {d:.1f}\"]")
    return out


def main():
    allc = list(csv.DictReader(open(os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), 'candidates_all.csv'))))
    known = {r['cw_source_name']: f"{r['name']} [{r['spt']}]" for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'known_catwise.csv'))) if r['cw_source_name']}
    # fallback for fast movers whose CatWISE motion is wrong (seen for some > 1"/yr objects): any SIMBAD ultracool
    # dwarf within 30" + 20 yr x mu of the CatWISE position
    ucd_rows = [u_ for u_ in csv.DictReader(open(os.path.join(ROOT, 'data', 'simbad_ucd.csv'))) if u_['ra'] and u_['dec']]
    ura = np.array([float(u_['ra']) for u_ in ucd_rows]); ude = np.array([float(u_['dec']) for u_ in ucd_rows])

    def ucd_wide(r):
        ra, de, mu = float(r['ra_pm']), float(r['dec_pm']), float(r['mu'])
        d = np.hypot((ura - ra + 180) % 360 - 180, 0) * np.cos(np.radians(de))
        d = np.hypot(d, ude - de) * 3600
        j = np.flatnonzero(d < 30 + 20 * mu)
        return '; '.join(f"{ucd_rows[k]['main_id']} [{ucd_rows[k]['sp_type']}; {d[k]:.0f}\"]" for k in j)

    for tag, key in (('candidates', 'confirmed'), ('control_hits', 'control_hit')):
        rows = [r for r in allc if r[key] == 'True']
        near = simbad_near(rows) if rows else {}
        for i, r in enumerate(rows):
            r['simbad_15as'] = ' | '.join(near.get(i, []))
            r['known_ucd'] = known.get(r['source_name'], '') or ucd_wide(r)
            ucd = any(t in r['simbad_15as'] for t in ('[BD*', '[BD?', '[LM*')) or any(
                (' T' in s or ' Y' in s or ' L' in s or ' sdT' in s or ' sdL' in s) for s in near.get(i, []))
            r['status'] = 'known UCD/low-mass' if (r['known_ucd'] or ucd) else ('SIMBAD object nearby' if r['simbad_15as'] else 'not in SIMBAD')
        rows.sort(key=lambda r: float(r['d_phot_pc']))
        with open(os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), f'{tag}.csv'), 'w', newline='') as fh:
            if rows:
                w = csv.DictWriter(fh, list(rows[0].keys())); w.writeheader(); w.writerows(rows)
        print(f'{tag}: {len(rows)}; ' + ', '.join(f"{s}: {sum(r['status'] == s for r in rows)}" for s in ('known UCD/low-mass', 'SIMBAD object nearby', 'not in SIMBAD')))
        for r in rows:
            print(f"  {r['source_name']} b={float(r['glat']):+.2f} W2={r['w2mpro_pm']} W1-W2={r['w1w2']} mu={r['mu']}\"/yr d~{r['d_phot_pc']}pc vt~{r['vtan_kms']} :: {r['status']} :: {r['known_ucd'] or r['simbad_15as'][:150]}")


if __name__ == '__main__':
    main()
