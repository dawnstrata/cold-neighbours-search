"""Follow-up vetting of the high-latitude T-dwarf candidates (README section "Vetting the T-dwarf candidates").

Each check is a sub-command; every output goes to results/highlat/followup/. Downloads (SIMPLE database, arXiv
source files) go to a temporary directory that is deleted afterwards, so nothing bulky is stored.

  .venv/bin/python src/followup.py vhs        # VHS DR6 J/Ks (ESO catalogue TAP)                 -> six_vhs.csv
  .venv/bin/python src/followup.py ukidss     # UKIDSS LAS DR11 (NOIRLab Astro Data Lab TAP)     -> six_ukidss.csv
  .venv/bin/python src/followup.py lsdr10     # Legacy Surveys DR10 griz (Astro Data Lab)        -> lsdr10.csv
  .venv/bin/python src/followup.py gaia       # Gaia DR3 counterpart, CatWISE parallax           -> gaia_parallax_check.csv
  .venv/bin/python src/followup.py companions # Gaia DR3 co-moving stars within 1 deg            -> six_wide_companions.csv
  .venv/bin/python src/followup.py simple     # SIMPLE archive (full SQLite database)            -> simple_check.csv
  .venv/bin/python src/followup.py arxiv      # coordinates in 2026 discovery papers' sources    -> arxiv_2026_sweep.csv,
                                              #                                                     byw2026_match.csv
  .venv/bin/python src/followup.py cutouts    # Legacy Surveys DR10 and PS1 izy images           -> docs/cutouts/
  .venv/bin/python src/followup.py all

Positions: CatWISE ra_pm/dec_pm refer to MJD 57170 (2015.40); pmra/pmdec are in arcsec/yr. Known T dwarfs
J204928.79-443146.9 (T7.3, Tinney et al. 2018), J193713.96-551440.0 (T4, Schneider et al. 2026) and, where useful,
J092906.93+040955.2 (T6.5, Kirkpatrick et al. 2011) are run alongside the five as positive controls.
"""
import csv, gzip, io, os, re, sqlite3, sys, tarfile, tempfile, time
import numpy as np, requests

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'results', 'highlat', 'followup')
T0 = 2015.40
FIVE = ['J092328.77-195927.1', 'J143327.65+092806.9', 'J104731.52+820036.8', 'J201201.07-062036.6', 'J171615.68+340159.2']
CTRL = ['J204928.79-443146.9', 'J193713.96-551440.0', 'J092906.93+040955.2']
DIST = {'J092328.77-195927.1': 27, 'J143327.65+092806.9': 38, 'J104731.52+820036.8': 40, 'J201201.07-062036.6': 46,
        'J171615.68+340159.2': 53, 'J204928.79-443146.9': 25, 'J193713.96-551440.0': 35}   # adopted, pc (note_figure.py)
ARXIV = ['2604.01323', '2611.37777', '2612.08216', '2612.00379', '2611.35138', '2611.34388', '2611.17519',
         '2604.08387', '2604.22012', '2612.17138', '2608.00046', '2612.27105', '2604.23668']
# 2607.26332 (CatWISE-2MASS-Gaia DR3) is not searched: it requires a Gaia parallax, and none of the five has one.

CAND = {r['source_name']: r for r in csv.DictReader(open(os.path.join(ROOT, 'results', 'highlat', 'candidates.csv')))}


def pos(n, epoch=T0):
    """Motion-propagated position (deg) of candidate n at a decimal-year epoch."""
    r = CAND[n]; ra, de = float(r['ra_pm']), float(r['dec_pm'])
    dt = epoch - T0
    return ra + float(r['pmra']) * dt / 3600 / np.cos(np.radians(de)), de + float(r['pmdec']) * dt / 3600


def sep(ra1, de1, ra2, de2):
    return np.hypot((np.asarray(ra1) - ra2) * np.cos(np.radians(de2)), np.asarray(de1) - de2) * 3600


def tap(url, q, **kw):
    p = dict(QUERY=q, FORMAT='csv', **kw)
    for i in range(3):
        try:
            t = requests.get(url, params=p, timeout=300).text
            return list(csv.DictReader(io.StringIO(t)))
        except requests.RequestException:
            time.sleep(10 * (i + 1))
    return []


def write(name, rows):
    with open(os.path.join(OUT, name), 'w', newline='') as fh:
        if rows:
            w = csv.DictWriter(fh, list(dict.fromkeys(k for r in rows for k in r))); w.writeheader(); w.writerows(rows)
        else:
            fh.write('none\n')
    print('wrote', name, len(rows), 'rows')


def fnum(x, lo=-100):
    try:
        v = float(x); return v if v > lo else np.nan
    except (TypeError, ValueError):
        return np.nan


def vhs():
    out = []
    for n in FIVE + CTRL[:2]:
        ra, de = pos(n)
        rows = tap('https://archive.eso.org/tap_cat/sync',
                   "SELECT RA2000,DEC2000,JMJD,YAPERMAG3,JAPERMAG3,JAPERMAG3ERR,HAPERMAG3,KSAPERMAG3,MERGEDCLASS FROM safcat.VHS_CAT_V3 "
                   f"WHERE CONTAINS(POINT('ICRS',RA2000,DEC2000),CIRCLE('ICRS',{ra},{de},{15/3600}))=1", REQUEST='doQuery', LANG='ADQL')
        if not rows or 'RA2000' not in rows[0]:
            out.append(dict(name=n, note='no VHS sources')); continue
        best = None
        for x in rows:
            mjd = fnum(x['JMJD'], 40000); ep = 2000 + ((mjd if mjd == mjd else 57000) - 51544.5) / 365.25
            s = sep(float(x['RA2000']), float(x['DEC2000']), *pos(n, ep))
            if best is None or s < best[0]:
                best = (s, x, ep)
        s, x, ep = best
        out.append(dict(name=n, sep=round(float(s), 2), epoch=round(ep, 2), Y=fnum(x['YAPERMAG3']), J=fnum(x['JAPERMAG3']),
                        eJ=fnum(x['JAPERMAG3ERR']), H=fnum(x['HAPERMAG3']), Ks=fnum(x['KSAPERMAG3']), cls=x['MERGEDCLASS'],
                        n_within15=len(rows)))
    write('six_vhs.csv', out)


DATALAB = 'https://datalab.noirlab.edu/tap/sync'


def box(n, r_arcsec):
    ra, de = pos(n); d = r_arcsec / 3600; dr = d / np.cos(np.radians(de))
    return f"ra BETWEEN {ra-dr} AND {ra+dr} AND dec BETWEEN {de-d} AND {de+d}"


def ukidss():
    out = []
    for n in FIVE:
        rows = tap(DATALAB, "SELECT ra,dec,epoch,yapermag3,j_1apermag3,hapermag3,kapermag3,mergedclass,mura,mudec "
                            f"FROM ukidss_dr11plus.lassource WHERE {box(n, 20)}", REQUEST='doQuery', LANG='ADQL')
        rows = [x for x in rows if 'ra' in x]
        if not rows:
            out.append(dict(name=n, survey='UKIDSS LAS DR11', note='no sources within 20 arcsec')); continue
        best = min(((sep(float(x['ra']), float(x['dec']), *pos(n, fnum(x['epoch']) if x['epoch'] else 2008)), x) for x in rows),
                   key=lambda t: t[0])
        s, x = best
        out.append(dict(name=n, survey='UKIDSS LAS DR11', sep=round(float(s), 2), epoch=round(float(x['epoch']), 2),
                        Y=fnum(x['yapermag3']), J=fnum(x['j_1apermag3']), H=fnum(x['hapermag3']), K=fnum(x['kapermag3']),
                        cls=x['mergedclass'], mura=x['mura'], mudec=x['mudec']))
    write('six_ukidss.csv', out)


def lsdr10():
    out = []
    for n in FIVE:
        rows = tap(DATALAB, "SELECT ra,dec,type,mag_g,mag_r,mag_i,mag_z,snr_g,snr_r,snr_i,snr_z,nobs_z "
                            f"FROM ls_dr10.tractor WHERE {box(n, 10)}", REQUEST='doQuery', LANG='ADQL')
        rows = [x for x in rows if 'ra' in x]
        if not rows:
            out.append(dict(name=n, note='no DR10 sources within 10 arcsec')); continue
        s, x = min(((sep(float(x['ra']), float(x['dec']), *pos(n)), x) for x in rows), key=lambda t: t[0])
        out.append(dict(name=n, sep=round(float(s), 2), **{k: x[k] for k in ('type', 'mag_g', 'mag_r', 'mag_i', 'mag_z',
                                                                            'snr_i', 'snr_z', 'nobs_z')}))
    write('lsdr10.csv', out)


IRSA = 'https://irsa.ipac.caltech.edu/TAP/sync'


def gaia():
    out = []
    for n in FIVE + CTRL:
        ra, de = pos(n, 2016.0)
        g = tap(IRSA, "SELECT source_id,ra,dec,phot_g_mean_mag,parallax FROM gaia_dr3_source "
                      f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{10/3600}))=1")
        g = [x for x in g if 'ra' in x]
        best = min(((sep(float(x['ra']), float(x['dec']), ra, de), x) for x in g), key=lambda t: t[0]) if g else None
        r = CAND[n]; d = DIST.get(n)
        out.append(dict(name=n, role='candidate' if n in FIVE else 'control',
                        gaia_nearest_arcsec=round(float(best[0]), 1) if best else '', gaia_G=best[1]['phot_g_mean_mag'] if best else '',
                        gaia_plx=best[1]['parallax'] if best else '', catwise_par_pm=r['par_pm'], catwise_par_pmsig=r['par_pmsig'],
                        expected_plx_mas=round(1000 / d) if d else ''))
    write('gaia_parallax_check.csv', out)


def companions():
    res = []
    for n in FIVE + ['J193713.96-551440.0']:
        r = CAND[n]; ra, de = pos(n); d = DIST[n]
        pa, pd = 1000 * float(r['pmra']), 1000 * float(r['pmdec']); e = 1000 * np.hypot(float(r['sigpmra']), float(r['sigpmdec']))
        g = tap(IRSA, "SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag FROM gaia_dr3_source "
                      f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},1.0))=1 "
                      f"AND parallax>{1000/(2.2*d):.2f} AND parallax<{1000/(0.45*d):.2f} AND parallax>5*parallax_error")
        for sign, kind in ((1, 'fwd'), (-1, 'rev')):          # 'rev' = the same search with the motion reversed (control)
            for x in (y for y in g if 'pmra' in y):
                dm = np.hypot(float(x['pmra']) - sign * pa, float(x['pmdec']) - sign * pd)
                if dm < max(3 * e, 0.25 * np.hypot(pa, pd)):
                    s = sep(float(x['ra']), float(x['dec']), ra, de)
                    res.append(dict(name=n, kind=kind, gaia=x['source_id'], sep_arcsec=round(float(s)), plx=x['parallax'][:6],
                                    pm=f"({float(x['pmra']):.0f},{float(x['pmdec']):.0f})", G=x['phot_g_mean_mag'][:5],
                                    dmu=round(float(dm)), au=round(float(s) * 1000 / float(x['parallax']))))
    write('six_wide_companions.csv', res)


def simple():
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, 'SIMPLE.sqlite')
        open(f, 'wb').write(requests.get('https://simple-bd-archive.org/download_sqlite', timeout=600).content)
        con = sqlite3.connect(f'file:{f}?mode=ro', uri=True)
        src = con.execute('SELECT source, ra, dec, reference FROM Sources').fetchall(); con.close()
    ra = np.array([x[1] if x[1] is not None else np.nan for x in src], float)
    de = np.array([x[2] if x[2] is not None else np.nan for x in src], float)
    print('SIMPLE sources:', len(src))
    out = []
    for n in FIVE + CTRL:
        a, d = pos(n, 2000.0)             # SIMPLE positions are mostly near J2000 epochs; 30" covers the motion
        s = sep(ra, de, a, d); i = int(np.nanargmin(s)); hit = s[i] < 30
        out.append(dict(source_name=n, simple_source=src[i][0] if hit else '', nearest_sep_arcsec=round(float(s[i]), 1),
                        simple_reference=src[i][3] if hit else ''))
    write('simple_check.csv', out)


DESIG = re.compile(r'J(\d{2})(\d{2})(\d{2}(?:\.\d+)?)\s*(\$?[-+−]\$?|\$-\$|\{-\}|--)\s*(\d{2})(\d{2})(\d{2}(?:\.\d+)?)?')
DECPAIR = re.compile(r'(?<![\d.])(\d{1,3}\.\d{4,})\$?\s*(?:&|,|\t| )\s*\$?([-+−]?\d{1,2}\.\d{4,})(?![\d.])')


def coords(txt):
    co = []
    for m in DESIG.finditer(txt):
        h, mi, s, sg, d, dm, ds = m.groups()
        r = 15 * (int(h) + int(mi) / 60 + float(s) / 3600); dd = int(d) + int(dm) / 60 + float(ds or 0) / 3600
        co.append((r, -dd if ('-' in sg or '−' in sg) else dd))
    for m in DECPAIR.finditer(txt):
        a, b = float(m.group(1)), float(m.group(2).replace('−', '-'))
        if a < 360 and abs(b) <= 90:
            co.append((a, b))
    return np.array(co) if co else np.zeros((0, 2))


def arxiv():
    targets = FIVE + CTRL[:2]
    summary, byw = [], []
    with tempfile.TemporaryDirectory() as tmp:
        for aid in ARXIV:
            b = requests.get(f'https://arxiv.org/e-print/{aid}', timeout=300).content
            texts = []
            try:
                with tarfile.open(fileobj=io.BytesIO(b)) as t:
                    for m in t.getmembers():
                        if m.isfile() and os.path.splitext(m.name)[1].lower() in ('.tex', '.txt', '.mrt', '.csv', '.dat', '.tsv', '') \
                                and m.size < 60e6:
                            texts.append((m.name, t.extractfile(m).read().decode('utf-8', 'ignore')))
            except tarfile.ReadError:
                try:
                    b = gzip.decompress(b)
                except OSError:
                    pass
                texts.append(('main.tex', b.decode('utf-8', 'ignore')))
            co = np.concatenate([coords(t) for _, t in texts]) if texts else np.zeros((0, 2))
            hits = []
            for n in targets:
                ra, de = pos(n, 2015.4)
                if len(co) and (s := sep(co[:, 0], co[:, 1], ra, de)).min() < 30:
                    hits.append(f'{n} @{s.min():.0f}"')
            summary.append(dict(arxiv_id=aid, n_positions_parsed=len(co), matches_within_30arcsec='; '.join(hits)))
            print(aid, len(co), hits or 'no matches')
            if aid == '2604.01323':          # Backyard Worlds 2026: match every SIMBAD-unknown mover, report types
                mrt = [t for nm, t in texts if nm.endswith('.mrt')]
                for line in (mrt[0].splitlines() if mrt else []):
                    if re.match(r'^J\d{6}\.\d\d[+-]\d{6}\.\d', line):
                        f = line.split('\t'); c1 = coords(f[0])
                        for fn in ('results/highlat/candidates.csv', 'results/candidates.csv'):
                            for r in csv.DictReader(open(os.path.join(ROOT, fn))):
                                if r['status'] == 'not in SIMBAD' and sep(c1[0, 0], c1[0, 1], float(r['ra_pm']), float(r['dec_pm'])) < 5:
                                    typ = [x.strip() for x in f if re.fullmatch(r'\s*[LTY]\d(\.\d)?\s*', x)]
                                    byw.append(dict(source_name=r['source_name'], byw_name=f[0].strip(),
                                                    sep=round(float(sep(c1[0, 0], c1[0, 1], float(r['ra_pm']), float(r['dec_pm']))), 2),
                                                    byw_type=';'.join(typ)))
            time.sleep(3)
    summary.append(dict(arxiv_id='2607.26332', n_positions_parsed='',
                        matches_within_30arcsec='not applicable: requires a Gaia DR3 parallax; none of the five has a Gaia counterpart'))
    write('arxiv_2026_sweep.csv', summary)
    write('byw2026_match.csv', byw)


def cutouts():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from PIL import Image
    from astropy.io import fits
    d = os.path.join(ROOT, 'docs', 'cutouts'); os.makedirs(d, exist_ok=True)
    fig, ax = plt.subplots(1, 5, figsize=(12, 2.9), dpi=110)
    for a, n in zip(ax, FIVE):
        ra, de = pos(n)
        im = Image.open(io.BytesIO(requests.get('https://www.legacysurvey.org/viewer/cutout.jpg', timeout=120,
                                                params=dict(ra=ra, dec=de, layer='ls-dr10', pixscale=0.262, size=150)).content))
        a.imshow(im); a.plot(75, 75, 'o', mfc='none', mec='lime', ms=22, mew=1)
        a.set_title(f'CWISE {n}', fontsize=7); a.set_xticks([]); a.set_yticks([])
    fig.suptitle('Legacy Surveys DR10 g/r/i/z colour images, 39" across, N up E left; circle = CatWISE position at 2015.4 (r = 4")', fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(d, 'five_ls_dr10.png')); plt.close(fig)
    n = 'J201201.07-062036.6'; ra, de = pos(n); ep = 2012.5; pra, pde = pos(n, ep)
    fig, ax = plt.subplots(1, 3, figsize=(8, 3), dpi=110)
    for a, f in zip(ax, 'izy'):
        t = requests.get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py', params=dict(ra=ra, dec=de, filters=f), timeout=120).text
        fn = t.splitlines()[1].split()[7]
        img = fits.open(io.BytesIO(requests.get('https://ps1images.stsci.edu/cgi-bin/fitscut.cgi', timeout=180,
                                                params=dict(ra=ra, dec=de, size=160, format='fits', red=fn)).content))[0].data
        lo, hi = np.nanpercentile(img, [5, 99.5]); a.imshow(img, origin='lower', cmap='gray_r', vmin=lo, vmax=hi)
        a.plot(80 - (pra - ra) * np.cos(np.radians(de)) * 3600 / 0.25, 80 + (pde - de) * 3600 / 0.25, 'o', mfc='none', mec='r', ms=20)
        a.set_title(f'PS1 {f}', fontsize=8); a.set_xticks([]); a.set_yticks([])
    fig.suptitle(f'CWISE {n}: Pan-STARRS1 stacks, 40" across, N up E left; red = predicted position at ~{ep}', fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(d, 'J2012_ps1_izy.png')); plt.close(fig)
    print('wrote docs/cutouts/')


def uhs():
    """UKIRT Hemisphere Survey DR3 (WFAU WSA; 0<dec<60): J (and K where taken) for the candidates it covers, with
    each detection's own epoch compared with the motion-propagated position. The WSA region form returns HTML."""
    import re, html as H
    url = 'http://wsa.roe.ac.uk:8080/wsa/WSASQL'
    cols = 'sourceID,ra,dec,epoch,jAperMag3,jAperMag3Err,kAperMag3,kAperMag3Err,mergedClass'
    rows = []
    for n in FIVE + CTRL:
        ra0, de0 = pos(n)
        if not 0 < de0 < 60:
            continue
        p = dict(database='UHSDR3', programmeID=107, **{'from': 'source'}, formaction='region', ra=ra0, dec=de0, sys='J',
                 radius=0.25, xSize='', ySize='', boxAlignment='RADec', emailAddress='', format='HTML', compress='NONE',
                 rows=30, select=cols, where='', disp='', archive='WSA')
        t = requests.get(url, params=p, timeout=600).text
        cells = [H.unescape(re.sub('<[^>]*>', '', c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', t, re.S)]
        nums = [c for c in cells if re.fullmatch(r'[+-]?[0-9.]+(E[+-]?[0-9]+)?', c)]
        k = len(cols.split(',')) + 2                     # row number + columns + distance
        found = False
        for i in range(0, len(nums) - k + 1, k):
            v = dict(zip(['row'] + cols.split(',') + ['dist_arcmin'], nums[i:i + k]))
            ep = float(v['epoch']); pr, pd = pos(n, ep)
            s_ = float(sep(float(v['ra']), float(v['dec']), pr, pd))
            if s_ > 2:
                continue
            found = True
            rows.append(dict(name=n, epoch=round(ep, 3), sep_pred_arcsec=round(s_, 2), J=fnum(v['jAperMag3']),
                             eJ=fnum(v['jAperMag3Err'], 0), K=fnum(v['kAperMag3']), eK=fnum(v['kAperMag3Err'], 0),
                             mergedClass=v['mergedClass'], note=''))
        if not found:
            rows.append(dict(name=n, note='no UHS DR3 detection within 2 arcsec of the predicted position'))
    write('uhs.csv', rows)


STEPS = dict(vhs=vhs, ukidss=ukidss, lsdr10=lsdr10, gaia=gaia, companions=companions, simple=simple, uhs=uhs, arxiv=arxiv, cutouts=cutouts)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    todo = sys.argv[1:] or ['all']
    for s in (list(STEPS) if todo == ['all'] else todo):
        print('==', s); STEPS[s]()
