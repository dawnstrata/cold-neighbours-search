"""Known ultracool dwarfs (SIMBAD: spectral type L/T/Y or otype BD*/BD?) cross-matched to CatWISE2020 at IRSA by
table upload. SIMBAD positions are moved to the CatWISE reference epoch (2015.405) with SIMBAD's proper motion
(epoch J2000 assumed); objects without a SIMBAD PM are matched with a wider radius.

Outputs data/known_catwise.csv: one row per known dwarf with its nearest CatWISE match (no colour/motion cuts),
used (i) to calibrate absolute W2 vs W1-W2 (dwarfs with SIMBAD parallaxes) and (ii) as the blind-recovery set.

  .venv/bin/python src/known.py
"""
import csv
import io
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import tap  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT = 15.405


def spt_num(s):
    """L0 -> 10, T0 -> 20, Y0 -> 30; None if not L/T/Y."""
    s = (s or '').strip()
    for k, base in (('L', 10), ('T', 20), ('Y', 30)):
        i = s.find(k)
        if i >= 0 and (i == 0 or not s[i - 1].isalpha()) and i < 3:
            j = i + 1; v = ''
            while j < len(s) and (s[j].isdigit() or s[j] == '.'):
                v += s[j]; j += 1
            try:
                return base + float(v) if v else base + 0.0
            except ValueError:
                return None
    return None


def load_simbad():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'simbad_ucd.csv'))))
    out = []
    for r in rows:
        f = lambda k: float(r[k]) if r[k] not in ('', None) else np.nan
        ra, dec, pmra, pmdec = f('ra'), f('dec'), f('pmra'), f('pmdec')
        has = np.isfinite(pmra) and np.isfinite(pmdec)
        ra2 = ra + (pmra if has else 0) / 3.6e6 * DT / np.cos(np.radians(dec))
        de2 = dec + (pmdec if has else 0) / 3.6e6 * DT
        out.append(dict(name=r['main_id'], ra=ra, dec=dec, ra15=ra2, dec15=de2, pmra=pmra, pmdec=pmdec,
                        plx=f('plx_value'), spt=r['sp_type'], sptn=spt_num(r['sp_type']), otype=r['otype'], haspm=has))
    return out


def votable(rows):
    head = ('<?xml version="1.0"?><VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE>'
            '<TABLE name="t"><FIELD name="id" datatype="int"/><FIELD name="ra" datatype="double"/>'
            '<FIELD name="dec" datatype="double"/><FIELD name="rad" datatype="double"/><DATA><TABLEDATA>')
    body = ''.join(f'<TR><TD>{i}</TD><TD>{r["ra15"]:.7f}</TD><TD>{r["dec15"]:.7f}</TD><TD>{r["rad"]:.6f}</TD></TR>'
                   for i, r in enumerate(rows))
    return head + body + '</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>'


COLS = ('c.source_name,c.ra_pm,c.dec_pm,c.pmra,c.pmdec,c.sigpmra,c.sigpmdec,c.w1mpro_pm,c.w2mpro_pm,c.w2snr_pm,'
        'c.ab_flags,c.cc_flags,c.nb,c.glat')


def main():
    kn = [r for r in load_simbad() if r['sptn'] is not None and r['sptn'] >= 15]   # L5 and later
    for r in kn:
        r['rad'] = (4.0 if r['haspm'] else 12.0) / 3600
    print(len(kn), 'known L5-Y dwarfs in SIMBAD')
    res = {}
    for k in range(0, len(kn), 1500):
        part = kn[k:k + 1500]
        q = (f'SELECT t.id, {COLS} FROM TAP_UPLOAD.t AS t, catwise_2020 AS c WHERE '
             "CONTAINS(POINT('ICRS',c.ra,c.dec),CIRCLE('ICRS',t.ra,t.dec,t.rad))=1")
        import requests
        r = requests.post(tap.IRSA[0] + '/sync', data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv',
                          'UPLOAD': 't,param:t', 'QUERY': q}, files={'t': ('t.xml', votable(part))}, timeout=1800)
        txt = r.text
        if not txt.startswith('id'):
            raise RuntimeError(txt[:300])
        for row in csv.DictReader(io.StringIO(txt)):
            i = k + int(row['id'])
            d = np.hypot((float(row['ra_pm']) - kn[i]['ra15']) * np.cos(np.radians(kn[i]['dec15'])),
                         float(row['dec_pm']) - kn[i]['dec15']) * 3600
            if i not in res or d < res[i]['sep']:
                row['sep'] = d
                res[i] = row
        print(f'  {k + len(part)}/{len(kn)} done, {len(res)} matched', flush=True)
    keys = ['name', 'ra', 'dec', 'pmra', 'pmdec', 'plx', 'spt', 'sptn', 'otype', 'haspm']
    ck = ['source_name', 'ra_pm', 'dec_pm', 'pmra', 'pmdec', 'sigpmra', 'sigpmdec', 'w1mpro_pm', 'w2mpro_pm',
          'w2snr_pm', 'ab_flags', 'cc_flags', 'nb', 'glat', 'sep']
    with open(os.path.join(ROOT, 'data', 'known_catwise.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(keys + ['cw_' + c for c in ck])
        for i, r in enumerate(kn):
            m = res.get(i, {})
            w.writerow([r[k] for k in keys] + [m.get(c, '') for c in ck])


if __name__ == '__main__':
    main()
