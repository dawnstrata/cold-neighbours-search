"""Literature novelty check: every VizieR catalogue with a source within R arcsec of each candidate, at its CatWISE
position (2015.4) and at its J2000 back-propagated position. Large generic surveys are listed separately; anything
else (in particular brown-dwarf / motion / Backyard Worlds tables) is flagged. Writes results/vizier_any.csv.

  .venv/bin/python src/vizier_any.py [results/candidates.csv] [R]
"""
import csv
import os
import re
import sys
import time

import numpy as np
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'
GENERIC = re.compile(r'^(I/|II/(246|281|311|312|314|319|328|335|336|338|339|340|341|348|349|358|363|365|367|368|370|371|373|376|379|380|381|383|387|389)|V/(139|147|154|157)|J/AJ/161/147|J/MNRAS/482/4570)')
INTEREST = re.compile(r'brown|dwarf|ultracool|Backyard|motion|CatWISE|T and Y|substellar|L and T|cold|nearby|neighbo', re.I)


def catalogs(ra, dec, r):
    for k in range(4):
        try:
            t = requests.get(URL, params={'-c': f'{ra:.6f} {dec:+.6f}', '-c.rs': r, '-out.max': 1}, timeout=300).text
            if 'CatalogsExamined' in t:
                break
        except requests.RequestException:
            pass
        time.sleep(20 * (k + 1))
    else:
        return None
    # VizieR prints a #Name/#Title header for every catalogue examined, matched or not: keep only tables with rows
    out, name, title, data = {}, None, '', False
    for line in t.splitlines():
        if line.startswith('#Name:'):
            name, data = line.split()[1], False
        elif line.startswith('#Title:'):
            title = line[7:].strip()
        elif line.startswith('#') or not line.strip():
            continue
        elif line.startswith('--'):
            data = True
        elif data and name:
            out.setdefault(name.rsplit('/', 1)[0] if name.count('/') > 2 else name, title)
    return list(out.items())


def main(path, r):
    res = []
    for c in csv.DictReader(open(path)):
        if c.get('status', '').startswith('known'):
            continue
        ra, de = float(c['ra_pm']), float(c['dec_pm'])
        ra0 = ra - float(c['pmra']) * 15.405 / 3600 / np.cos(np.radians(de)); de0 = de - float(c['pmdec']) * 15.405 / 3600
        cats = {}
        for pos in ((ra, de), (ra0, de0)):
            for n, t in catalogs(*pos, r) or [('ERROR', 'query failed')]:
                cats[n] = t
        flag = {n: t for n, t in cats.items() if not GENERIC.match(n)}
        interest = {n: t for n, t in flag.items() if INTEREST.search(t)}
        row = dict(source_name=c['source_name'], n_catalogues=len(cats),
                   interesting='; '.join(f'{n} [{t[:70]}]' for n, t in interest.items()),
                   other_nongeneric='; '.join(f'{n} [{t[:50]}]' for n, t in flag.items() if n not in interest))
        res.append(row)
        print(row['source_name'], len(cats), '| INTEREST:', row['interesting'] or '-', '| other:', row['other_nongeneric'][:300] or '-', flush=True)
    with open(os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), 'vizier_any.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(res[0].keys())); w.writeheader(); w.writerows(res)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, os.environ.get('CNS_RES', 'results'), 'candidates.csv'),
         float(sys.argv[2]) if len(sys.argv) > 2 else 5.0)
