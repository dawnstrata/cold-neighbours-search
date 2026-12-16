"""Small TAP helper: sync with retries, falling back to async (SIMBAD is often 'too busy' for sync)."""
import io
import time

import requests

SIMBAD = ['https://simbad.cfa.harvard.edu/simbad/sim-tap', 'https://simbad.cds.unistra.fr/simbad/sim-tap']
IRSA = ['https://irsa.ipac.caltech.edu/TAP']


def _ok(t):
    return t and not t.lstrip().startswith('<') and 'QUERY_STATUS' not in t[:500]


def query(q, services, maxrec=500000, tries=6, timeout=900, files=None):
    err = ''
    for k in range(tries):
        base = services[k % len(services)]
        data = {'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': q, 'MAXREC': str(maxrec)}
        try:
            r = requests.post(base + '/sync', data=data, files=files, timeout=timeout)
            if r.status_code == 200 and _ok(r.text):
                return r.text
            err = f'sync {base} {r.status_code} {r.text[:200]!r}'
            # async attempt
            data['PHASE'] = 'RUN'
            r = requests.post(base + '/async', data=data, files=files, timeout=120, allow_redirects=False)
            job = r.headers.get('Location')
            if job:
                t0 = time.time()
                while time.time() - t0 < timeout:
                    ph = requests.get(job + '/phase', timeout=60).text.strip()
                    if ph == 'COMPLETED':
                        t = requests.get(job + '/results/result', timeout=timeout).text
                        if _ok(t):
                            return t
                        err = 'async result ' + t[:200]
                        break
                    if ph in ('ERROR', 'ABORTED'):
                        err = 'async ' + requests.get(job + '/error', timeout=60).text[:300]
                        break
                    time.sleep(10)
        except requests.RequestException as e:
            err = repr(e)[:200]
        time.sleep(20 * (k + 1))
    raise RuntimeError(err)
