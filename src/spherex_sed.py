"""Low-resolution 0.75-5 um spectra of point sources from public SPHEREx DR1 exposures (IRSA), by forced PSF
photometry at the (motion-propagated) position in every exposure that covers it.

A T dwarf has deep methane (CH4) absorption at ~1.6-1.8, ~2.2-2.4 and ~3.2-3.5 um and a bright 4-4.5 um peak; an
ordinary star has a smooth spectrum falling to the red. Each SPHEREx exposure samples one wavelength at a given sky
position (linear variable filters), so the spectrum is built from the ~400 exposures in the DR1 year.

For each exposure: an IRSA cutout (IMAGE, VARIANCE, FLAGS, EPSF, WCS-WAVE) is streamed, never stored. The source
position at the exposure epoch is converted to cutout pixels; the empirical PSF for that detector zone is shifted to
the sub-pixel position and fitted (amplitude + constant background, inverse-variance weights, flagged pixels
masked) over a 7x7-pixel box. Wavelength and bandwidth come from the WCS-WAVE table at the source's detector pixel.

  .venv/bin/python src/spherex_sed.py NAME RA DEC PMRA PMDEC [EPOCH]     # pm in arcsec/yr, position at EPOCH (2015.4)
Output: results/highlat/followup/spherex/<NAME>.csv (one row per exposure).
  .venv/bin/python src/spherex_sed.py plot NAME [NAME ...]     # -> docs/spherex_spectra.png
"""
import csv, io, os, sys, time, warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from scipy.ndimage import map_coordinates, shift as nd_shift

warnings.simplefilter('ignore', FITSFixedWarning)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'results', 'highlat', 'followup', 'spherex')
TAP = 'https://irsa.ipac.caltech.edu/TAP/sync'
CUT = 'https://irsa.ipac.caltech.edu/ibe/cutout'
PIXSR = (6.15 / 206264.806) ** 2          # SPHEREx pixel solid angle (6.15")
# FLAGS bits that mean bad data (TRANSIENT, OVERFLOW, SUR_ERROR, NONFUNC, MISSING_DATA, HOT, COLD, NONLINEAR, PERSIST,
# OUTLIER, STREAK, BLOOM, SNOWBALL). Informational bits (SOURCE: 'pixel mapped to a known source', FULLSAMPLE,
# DICHROIC, CROSSTALK, GHOST*) are not masked; SOURCE is set on nearly every pixel near a catalogued star.
BAD = 1 | 2 | 4 | 64 | 512 | 1024 | 2048 | 32768 | 131072 | 524288 | 33554432 | 67108864 | 134217728


def exposures(ra, de):
    q = ("SELECT obs_id, energy_bandpassname, access_url FROM spherex.obscore "
         f"WHERE CONTAINS(POINT('ICRS',{ra},{de}),poly)=1")
    t = requests.get(TAP, params=dict(QUERY=q, FORMAT='csv'), timeout=900).text
    return list(csv.DictReader(io.StringIO(t)))


def l2path(obs_id, band):
    # obs_id e.g. 2025W18_1B_0015_1 ; datalink gives the exact versioned path, so ask it
    det = band.split('-D')[-1]
    u = f'https://irsa.ipac.caltech.edu/datalink/links/spherex?ID=ivo://irsa.ipac/spherex_dr1?{obs_id}/D{det}'
    for _ in range(3):
        try:
            t = requests.get(u, timeout=120).text
            i = t.find('spherex/dr1/level2/')
            if i >= 0:
                return t[i:t.find('.fits', i) + 5]
        except requests.RequestException:
            time.sleep(5)
    return None


def psf_native(epsf, fx, fy, n=7):
    """Sample the 5x-oversampled 33x33 ePSF on an n x n native grid centred on the source at sub-pixel offset."""
    ov = 5; c = (epsf.shape[0] - 1) / 2
    yy, xx = np.mgrid[0:n, 0:n] - (n - 1) / 2
    py = c + (yy - fy) * ov; px = c + (xx - fx) * ov
    return map_coordinates(epsf, [py, px], order=1, cval=0.0)


def one(row, ra0, de0, pmra, pmdec, ep0):
    path = l2path(row['obs_id'], row['energy_bandpassname'])
    if not path:
        return None
    for _ in range(3):
        try:
            r = requests.get(CUT, params=dict(ra=ra0, dec=de0, size=0.025, path=path), timeout=300)
            h = fits.open(io.BytesIO(r.content)); break
        except Exception:
            time.sleep(5)
    else:
        return None
    im, var, fl = h['IMAGE'].data.astype(float), h['VARIANCE'].data.astype(float), h['FLAGS'].data
    hd = h['IMAGE'].header
    mjd = h['VARIANCE'].header.get('MJD-AVG') or hd.get('MJD-AVG')
    ep = 2000 + (mjd - 51544.5) / 365.25
    ra = ra0 + pmra * (ep - ep0) / 3600 / np.cos(np.radians(de0)); de = de0 + pmdec * (ep - ep0) / 3600
    w = WCS(hd)
    x, y = (float(v) for v in w.all_world2pix(ra, de, 0))
    ix, iy = int(round(x)), int(round(y)); fx, fy = x - ix, y - iy
    n = 7; hw = n // 2
    if not (hw <= ix < im.shape[1] - hw and hw <= iy < im.shape[0] - hw):
        return None
    # detector (0-based active) pixel via the alternate linear WCS 'A'
    wa = WCS(hd, key='A'); xd, yd = (float(v) for v in wa.all_pix2world(x, y, 0))
    wt = h['WCS-WAVE'].data; gx = wt['X'][0] - 1; gy = wt['Y'][0] - 1; vals = wt['VALUES'][0]   # (9,9,2) [y][x][wave,bw]
    from scipy.interpolate import RegularGridInterpolator
    lam = float(RegularGridInterpolator((gy, gx), vals[:, :, 0], bounds_error=False, fill_value=None)((yd, xd)))
    bw = float(RegularGridInterpolator((gy, gx), vals[:, :, 1], bounds_error=False, fill_value=None)((yd, xd)))
    e = h['EPSF'].data
    k = int(np.argmin(np.hypot(e['XCENTER'] - xd, e['YCENTER'] - yd)))
    P = psf_native(np.array(e['EPSF'][k]).reshape(33, 33), fx, fy, n)
    norm = np.array(e['EPSF'][k]).sum() / 25.0
    D = im[iy - hw:iy + hw + 1, ix - hw:ix + hw + 1]; V = var[iy - hw:iy + hw + 1, ix - hw:ix + hw + 1]
    F = fl[iy - hw:iy + hw + 1, ix - hw:ix + hw + 1]
    good = np.isfinite(D) & np.isfinite(V) & (V > 0) & ((F & BAD) == 0)
    if good.sum() < 25 or good[hw - 1:hw + 2, hw - 1:hw + 2].sum() < 8:
        return dict(obs_id=row['obs_id'], band=row['energy_bandpassname'], epoch=round(ep, 4), lam_um=lam, bw_um=bw, ok=0)
    A = np.vstack([P[good], np.ones(good.sum())]).T; wgt = 1 / V[good]
    cov = np.linalg.inv(A.T @ (A * wgt[:, None])); amp, bkg = cov @ (A.T @ (D[good] * wgt))
    flux_ujy = amp * norm * 1e6 * PIXSR * 1e6          # MJy/sr * sr -> Jy -> uJy
    eflux = np.sqrt(cov[0, 0]) * norm * 1e6 * PIXSR * 1e6
    chi2 = float((((D[good] - A @ [amp, bkg]) ** 2) * wgt).sum() / max(good.sum() - 2, 1))
    return dict(obs_id=row['obs_id'], band=row['energy_bandpassname'], epoch=round(ep, 4), lam_um=round(lam, 4),
                bw_um=round(bw, 4), flux_uJy=round(flux_ujy, 3), eflux_uJy=round(eflux, 3), chi2r=round(chi2, 2),
                x=round(x, 2), y=round(y, 2), ok=1)


def run(name, ra, de, pmra, pmdec, ep0=2015.4):
    os.makedirs(OUT, exist_ok=True)
    ex = exposures(ra, de); print(name, len(ex), 'exposures', flush=True)
    with ThreadPoolExecutor(8) as pool:
        res = [r for r in pool.map(lambda r: one(r, ra, de, pmra, pmdec, ep0), ex) if r]
    res.sort(key=lambda r: r['lam_um'])
    with open(os.path.join(OUT, f'{name}.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(dict.fromkeys(k for r in res for k in r))); w.writeheader(); w.writerows(res)
    print(name, sum(r['ok'] for r in res), 'good photometry points', flush=True)
    return res


def plot(names, out=os.path.join(ROOT, 'docs', 'spherex_spectra.png'), dlam=0.06):
    """Inverse-variance-binned spectra (fixed-width wavelength bins), each source normalised at 4.0-4.6 um. A T dwarf
    shows CH4 troughs at ~1.6-1.8 / 2.2-2.4 / 3.2-3.6 um relative to the J/H/K peaks and the 4-4.6 um peak."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(len(names), 1, figsize=(7, 2.4 * len(names)), sharex=True)
    ax = np.atleast_1d(ax)
    for a, n in zip(ax, names):
        r = [x for x in csv.DictReader(open(os.path.join(OUT, f'{n}.csv'))) if x['ok'] == '1']
        l, f, e = (np.array([float(x[k]) for x in r]) for k in ('lam_um', 'flux_uJy', 'eflux_uJy'))
        bins = np.arange(0.75, 5.0 + dlam, dlam); c, m, s = [], [], []
        for lo in bins[:-1]:
            k = (l >= lo) & (l < lo + dlam) & (e > 0)
            if k.sum() >= 2:
                w = 1 / e[k] ** 2; c.append(lo + dlam / 2); m.append((f[k] * w).sum() / w.sum()); s.append(w.sum() ** -0.5)
        c, m, s = map(np.array, (c, m, s))
        ref = m[(c > 4.0) & (c < 4.6)]; nrm = np.nanmedian(ref) if len(ref) and np.nanmedian(ref) > 0 else 1.0
        a.errorbar(c, m / nrm, s / nrm, fmt='o', ms=3, color='k', lw=0.8)
        for lo, hi in ((1.6, 1.8), (2.2, 2.4), (3.2, 3.6)):
            a.axvspan(lo, hi, color='tab:orange', alpha=0.15, lw=0)
        a.axhline(0, color='0.6', lw=0.5); a.set_ylabel('F$_\\nu$ / F$_\\nu$(4.0-4.6)')
        a.text(0.01, 0.88, f'{n}  ({len(r)} exposures)', transform=a.transAxes, fontsize=9)
    ax[-1].set_xlabel('wavelength (um); shaded: CH4 bands')
    fig.tight_layout(); fig.savefig(out, dpi=130); plt.close(fig); print('wrote', out)


def wmean(l, f, e, lo, hi):
    k = (l >= lo) & (l < hi) & (e > 0)
    if k.sum() < 3:
        return np.nan, np.nan
    w = 1 / e[k] ** 2
    return (f[k] * w).sum() / w.sum(), w.sum() ** -0.5


def indices(names):
    """Methane indices from the per-exposure photometry (inverse-variance means in wavelength windows):
         CH4_3.3 = F(3.20-3.55) / F(3.90-4.20)   -- CH4 fundamental vs the 4 um peak; ~0.1 for T dwarfs
         CH4_H   = F(1.62-1.75) / F(1.52-1.60)   -- CH4 overtone on the red side of the H peak; <1 for T dwarfs
    Writes results/highlat/followup/spherex/indices.csv."""
    rows = []
    for n in names:
        r = [x for x in csv.DictReader(open(os.path.join(OUT, f'{n}.csv'))) if x['ok'] == '1']
        l, f, e = (np.array([float(x[k]) for x in r]) for k in ('lam_um', 'flux_uJy', 'eflux_uJy'))
        out = dict(name=n, n_good=len(r))
        for key, (a, b) in dict(CH4_3p3=((3.20, 3.55), (3.90, 4.20)), CH4_H=((1.62, 1.75), (1.52, 1.60))).items():
            (fa, ea), (fb, eb) = wmean(l, f, e, *a), wmean(l, f, e, *b)
            out[key] = round(fa / fb, 3); out['e' + key] = round(abs(fa / fb) * np.hypot(ea / fa, eb / fb), 3)
        for nm, (lo, hi) in dict(F_J=(1.20, 1.32), F_H=(1.52, 1.60), F_K=(2.05, 2.15), F_4um=(3.90, 4.20)).items():
            out[nm + '_uJy'], out['e' + nm] = (round(v, 1) for v in wmean(l, f, e, lo, hi))
        rows.append(out); print(out)
    with open(os.path.join(OUT, 'indices.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == '__main__' and sys.argv[1:2] == ['plot']:
    plot(sys.argv[2:])
elif __name__ == '__main__' and sys.argv[1:2] == ['index']:
    indices(sys.argv[2:])
elif __name__ == '__main__':
    a = sys.argv[1:]
    run(a[0], float(a[1]), float(a[2]), float(a[3]), float(a[4]), float(a[5]) if len(a) > 5 else 2015.4)
