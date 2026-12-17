"""Wide co-moving companions: every quality red mover (CatWISE, from candidates_all*.csv: motion S/N >= 6, W2 S/N >= 10,
clean flags, W1-W2 > 1) is matched against Gaia DR3 by table upload at IRSA. A Gaia star is a co-moving primary if
    * it lies within 10,000 au projected at the Gaia star's own distance (1/parallax), up to 0.1 deg (10,000 au reaches 100 pc; 5,000 au at 50 pc);
    * its parallax is significant (parallax_over_error > 5) and > 2 mas (d < 500 pc);
    * its proper motion matches within max(3 sigma_CatWISE, 15% of |mu|, 20 mas/yr);
    * the brown dwarf's W2 is consistent with that distance: |M_W2 - M_W2(W1-W2)| < 2 mag.
Control: the identical search with the CatWISE motion reversed. Writes results/cpm_scan[_tag].csv.

  .venv/bin/python src/cpm_scan.py results/candidates_all.csv plane
"""
import csv
import io
import os
import sys
import time

import numpy as np
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IRSA = 'https://irsa.ipac.caltech.edu/TAP/sync'
MW2_POLY = [-0.1694, 1.6744, 10.3795]
CHUNK = 400


def votable(rows):
    head = ('<?xml version="1.0"?><VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE>'
            '<TABLE name="t"><FIELD name="id" datatype="int"/><FIELD name="ra" datatype="double"/>'
            '<FIELD name="dec" datatype="double"/><FIELD name="pa" datatype="double"/><FIELD name="pd" datatype="double"/>'
            '<FIELD name="tol" datatype="double"/><DATA><TABLEDATA>')
    return head + ''.join(f'<TR><TD>{i}</TD><TD>{ra:.7f}</TD><TD>{de:.7f}</TD><TD>{pa:.2f}</TD><TD>{pd:.2f}</TD><TD>{tol:.2f}</TD></TR>'
                          for i, ra, de, pa, pd, tol in rows) + '</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>'


def query(rows):
    q = ("SELECT t.id, g.source_id, g.ra, g.dec, g.phot_g_mean_mag, g.bp_rp, g.pmra, g.pmdec, g.parallax, g.parallax_error "
         "FROM TAP_UPLOAD.t AS t, gaia_dr3_source AS g WHERE "
         "CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',t.ra,t.dec,0.1))=1 AND g.parallax > 2 AND "
         "g.parallax_over_error > 5 AND g.pmra BETWEEN t.pa - t.tol AND t.pa + t.tol AND "
         "g.pmdec BETWEEN t.pd - t.tol AND t.pd + t.tol")
    for k in range(6):
        try:
            r = requests.post(IRSA, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'UPLOAD': 't,param:t',
                                          'QUERY': q}, files={'t': ('t.xml', votable(rows))}, timeout=3600)
            if r.text.startswith('id'):
                return list(csv.DictReader(io.StringIO(r.text)))
            err = r.text[:300]
        except requests.RequestException as e:
            err = repr(e)
        time.sleep(30 * (k + 1))
    raise RuntimeError(err)


def main(path, tag):
    src = list(csv.DictReader(open(path)))
    out_path = os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), f'cpm_scan_{tag}.csv')
    done = set()
    if os.path.exists(out_path):
        done = {r['chunk'] for r in csv.DictReader(open(out_path))}
    fields = ['chunk', 'mode', 'source_name', 'ra_pm', 'dec_pm', 'glat', 'w2mpro_pm', 'w1w2', 'mu', 'pmra', 'pmdec',
              'gaia_source_id', 'sep_as', 'sep_au', 'G', 'bp_rp', 'g_pmra', 'g_pmdec', 'plx', 'plx_err', 'dpm_mas', 'MW2', 'MW2_pred']
    new = not os.path.exists(out_path)
    fh = open(out_path, 'a', newline=''); w = csv.DictWriter(fh, fields)
    if new:
        w.writeheader()
    t0 = time.time()
    for k in range(0, len(src), CHUNK):
        ck = str(k // CHUNK)
        part = src[k:k + CHUNK]
        if ck in done:
            continue
        for sgn, mode in ((1, 'cpm'), (-1, 'reversed')):
            rows = []
            for i, r in enumerate(part):
                pa, pd = sgn * float(r['pmra']) * 1000, sgn * float(r['pmdec']) * 1000
                tol = max(3000 * np.hypot(float(r['sigpmra']), float(r['sigpmdec'])) / np.sqrt(2), 0.15 * np.hypot(pa, pd), 20)
                rows.append((i, float(r['ra_pm']), float(r['dec_pm']), pa, pd, tol))
            hits = query(rows)
            for h in hits:
                i = int(h['id']); r = part[i]; tol = rows[i][5]
                ra, de = float(r['ra_pm']), float(r['dec_pm'])
                sep = np.hypot((float(h['ra']) - ra) * np.cos(np.radians(de)), float(h['dec']) - de) * 3600
                plx = float(h['parallax'])
                dpm = np.hypot(float(h['pmra']) - rows[i][3], float(h['pmdec']) - rows[i][4])
                c = float(r['w1w2']); mw2 = float(r['w2mpro_pm']) + 5 * np.log10(plx / 100)
                pred = float(np.polyval(MW2_POLY, np.clip(c, 0.5, 3.8)))
                if sep * 1000 / plx > 1e4 or dpm > tol or abs(mw2 - pred) > 2.0:
                    continue
                w.writerow(dict(chunk=ck, mode=mode, source_name=r['source_name'], ra_pm=ra, dec_pm=de, glat=r['glat'],
                                w2mpro_pm=r['w2mpro_pm'], w1w2=r['w1w2'], mu=r['mu'], pmra=r['pmra'], pmdec=r['pmdec'],
                                gaia_source_id=h['source_id'], sep_as=round(sep, 1), sep_au=round(sep * 1000 / plx),
                                G=h['phot_g_mean_mag'], bp_rp=h['bp_rp'], g_pmra=h['pmra'], g_pmdec=h['pmdec'], plx=plx,
                                plx_err=h['parallax_error'], dpm_mas=round(dpm, 1), MW2=round(mw2, 2), MW2_pred=round(pred, 2)))
        # mark the chunk as done even if it had no hits
        w.writerow({**{f: '' for f in fields}, 'chunk': ck, 'mode': 'done'})
        fh.flush()
        print(f'chunk {ck}/{len(src) // CHUNK}: {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
