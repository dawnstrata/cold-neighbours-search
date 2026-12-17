"""Novelty check against published brown-dwarf discovery / census tables in VizieR (CfA mirror ASU cone), for
candidates SIMBAD does not know. Cone of 20" at the CatWISE position and at the J2000 back-propagated position.
Writes <CNS_RES>/bd_lists.csv.

  .venv/bin/python src/bd_lists.py
"""
import csv
import os
import re
import time

import numpy as np
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, os.environ.get('CNS_RES', 'results'))
URL = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'
SOURCES = ['J/ApJS/253/7', 'J/ApJS/271/55', 'J/ApJ/889/74', 'J/ApJ/899/123', 'J/ApJS/240/19', 'J/AJ/159/257',
           'J/AJ/161/42', 'J/ApJ/867/109', 'J/AJ/167/253', 'J/ApJ/911/7', 'J/AJ/166/57', 'J/ApJS/247/69',
           'J/ApJ/883/205', 'J/AJ/165/36', 'J/ApJ/935/15', 'J/AJ/155/34', 'J/ApJS/205/6', 'J/ApJ/753/156',
           'J/ApJS/197/19', 'J/AJ/157/101', 'J/ApJ/862/173', 'J/AJ/163/242',
           'J/A+A/695/A195', 'J/AJ/168/211', 'J/MNRAS/489/5301', 'J/MNRAS/522/1951', 'J/AJ/144/148']


def tables_with_rows(t):
    """Names of the tables that returned data rows (VizieR prints a #Name header for every table queried)."""
    hits, name, data = set(), None, False
    for line in t.splitlines():
        if line.startswith('#Name:'):
            name, data = line.split()[1], False
        elif line.startswith('#') or not line.strip():
            continue
        elif line.startswith('--'):
            data = True
        elif data and name:
            hits.add(name.rsplit('/', 1)[0] if name.count('/') > 2 else name)
    return sorted(hits)


def cone(ra, dec, r=20):
    for k in range(4):
        try:
            t = requests.get(URL, params={'-source': ' '.join(SOURCES), '-c': f'{ra:.6f} {dec:+.6f}', '-c.rs': r,
                                          '-out.max': 5}, timeout=180).text
            if '#' in t[:200] or 'Catalog' in t:
                return tables_with_rows(t)
        except requests.RequestException:
            pass
        time.sleep(15 * (k + 1))
    return None


def main():
    rows = [r for r in csv.DictReader(open(os.path.join(RES, 'candidates.csv'))) if r['status'] == 'not in SIMBAD']
    out = []
    for r in rows:
        ra, de = float(r['ra_pm']), float(r['dec_pm'])
        ra0 = ra - float(r['pmra']) * 15.405 / 3600 / np.cos(np.radians(de)); de0 = de - float(r['pmdec']) * 15.405 / 3600
        a, b = cone(ra, de), cone(ra0, de0)
        hits = 'query failed' if a is None and b is None else ';'.join(sorted(set((a or []) + (b or []))))
        out.append(dict(source_name=r['source_name'], bd_lists=hits))
        print(r['source_name'], hits or '-', flush=True)
    with open(os.path.join(RES, 'bd_lists.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, ['source_name', 'bd_lists']); w.writeheader(); w.writerows(out)
    print('in a BD table:', sum(bool(o['bd_lists']) and o['bd_lists'] != 'query failed' for o in out), '/', len(out))


if __name__ == '__main__':
    main()
