"""Time-series W2 'blinks' for the T-dwarf candidates (the standard by-eye mover check).

For each object: find every WISE W2 single-exposure frame covering it (AllWISE-era 2010 and NEOWISE-R 2014-2024)
from IRSA IBE, group them into ~6-monthly visits, download small cutouts (nothing bulky is stored), resample each
onto a common north-up grid centred on the fixed CatWISE position, median-stack each visit, and write:
  - docs/blinks/<name>_w2.gif   : the animation, one frame per visit, with the CatWISE-predicted position marked
  - docs/blinks/<name>_w2.png   : first, middle and last visit side by side
  - results/highlat/followup/blink_centroids.csv : per-visit centroid (sky-subtracted, found from a fixed start,
    independent of the prediction), for a
    quantitative check that the source moves as CatWISE predicts.
Usage: python src/blink.py J092328.77-195927.1 [...]
       python src/blink.py --fit results/highlat/followup/blink_centroids.csv   # motions vs CatWISE
Environment: CNS_BLINK_DIR (default docs/blinks), CNS_BLINK_CSV (default results/highlat/followup/blink_centroids.csv).
"""
import csv, gzip, io, os, sys, warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from scipy.ndimage import map_coordinates
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image

warnings.simplefilter('ignore', FITSFixedWarning)
H = os.path.join(os.path.dirname(__file__), '..')
IBE = 'https://irsa.ipac.caltech.edu/ibe'
SETS = [('allsky', '4band_p1bm_frm'), ('allsky', '3band_p1bm_frm'), ('allsky', '2band_p1bm_frm'), ('neowiser', 'p1bm_frm')]
HALF, PIX = 30.0, 2.75 / 2        # output grid: +-30" at 1.375"/pix (half the WISE pixel)
MAXF = 12                         # frames per visit
BDIR = os.environ.get('CNS_BLINK_DIR', 'docs/blinks')
BCSV = os.environ.get('CNS_BLINK_CSV', 'results/highlat/followup/blink_centroids.csv')


def frames(ra, de):
    out = []
    for mission, tab in SETS:
        r = requests.get(f'{IBE}/search/wise/{mission}/{tab}', params=dict(POS=f'{ra},{de}', where='band=2', ct='csv'), timeout=300)
        for x in csv.DictReader(io.StringIO(r.text)):
            if x.get('qual_frame') in ('0', None, ''):
                continue
            x['mission'], x['tab'] = mission, tab
            out.append(x)
    return out


def cutout(x, ra, de):
    s, f = x['scan_id'], int(x['frame_num'])
    url = (f"{IBE}/data/wise/{x['mission']}/{x['tab']}/{x['scangrp']}/{s}/{f:03d}/{s}{f:03d}-w2-int-1b.fits"
           f"?center={ra},{de}&size=80arcsec")
    for _ in range(3):
        try:
            r = requests.get(url, timeout=120)
            b = r.content
            if r.ok and b[:2] == b'\x1f\x8b':
                b = gzip.decompress(b)
            if r.ok and b[:6] == b'SIMPLE':
                return fits.open(io.BytesIO(b))[0]
        except requests.RequestException:
            pass
    return None


def resample(hdu, ra, de):
    n = int(2 * HALF / PIX) + 1
    off = (np.arange(n) - n // 2) * PIX / 3600
    dy, dx = np.meshgrid(off, off, indexing='ij')
    rr = ra - dx / np.cos(np.radians(de)); dd = de + dy          # east to the left
    w = WCS(hdu.header)
    px, py = w.all_world2pix(rr, dd, 0)
    img = hdu.data.astype(float)
    img = img - np.nanmedian(img)
    return map_coordinates(img, [py, px], order=1, cval=np.nan)


def main(names):
    cand = {r['source_name']: r for r in csv.DictReader(open(os.path.join(H, 'results/highlat/candidates.csv')))}
    os.makedirs(os.path.join(H, BDIR), exist_ok=True)
    rows = []
    for name in names:
        c = cand[name]
        ra, de = float(c['ra_pm']), float(c['dec_pm'])
        pa, pd = 1000 * float(c['pmra']), 1000 * float(c['pmdec'])   # CatWISE gives arcsec/yr; mas/yr here
        t0 = 2015.4                                                 # ra_pm/dec_pm are at MJD 57170
        fr = sorted(frames(ra, de), key=lambda x: float(x['mjd_obs']))
        visits, cur = [], []
        for x in fr:
            if cur and float(x['mjd_obs']) - float(cur[-1]['mjd_obs']) > 30:
                visits.append(cur); cur = []
            cur.append(x)
        if cur:
            visits.append(cur)
        stacks = []
        for v in visits:
            pick = v[:: max(1, len(v) // MAXF)][:MAXF]
            with ThreadPoolExecutor(8) as ex:
                hd = [h for h in ex.map(lambda x: cutout(x, ra, de), pick) if h is not None]
            if len(hd) < 3:
                continue
            st = np.nanmedian([resample(h, ra, de) for h in hd], axis=0)
            ep = 2000 + (np.mean([float(x['mjd_obs']) for x in pick]) - 51544.5) / 365.25
            stacks.append((ep, st, len(hd)))
        if not stacks:
            print(name, 'no usable visits'); continue
        n = stacks[0][1].shape[0]; c0 = n // 2
        lo, hi = np.nanpercentile(np.concatenate([s.ravel() for _, s, _ in stacks]), [5, 99.7])
        gif = []
        for ep, st, k in stacks:
            ex_ = -pa * (ep - t0) / 1000 / PIX; ey = pd * (ep - t0) / 1000 / PIX     # predicted pixel offset
            # Centroid that does not use the prediction: subtract the stack's median sky, start every epoch at the
            # same fixed pixel (the 2015.4 position), and recentre a 7x7-pixel (~10") box on the light 3 times.
            # (An earlier version centred the box on the predicted position without sky subtraction, which pulls
            # the measured track towards the prediction; see README.)
            yy, xx = np.mgrid[0:n, 0:n]
            sky = st - np.nanmedian(st)
            cx = cy = 0.0
            for _ in range(3):
                m = (np.abs(xx - (c0 + cx)) <= 3) & (np.abs(yy - (c0 + cy)) <= 3) & np.isfinite(sky)
                wts = np.clip(sky[m], 0, None)
                if wts.sum() <= 0:
                    cx = cy = np.nan; break
                cx = (wts * xx[m]).sum() / wts.sum() - c0; cy = (wts * yy[m]).sum() / wts.sum() - c0
            rows.append(dict(name=name, epoch=round(ep, 3), n_frames=k,
                             pred_dx_arcsec=round(ex_ * PIX, 2), pred_dy_arcsec=round(ey * PIX, 2),
                             cen_dx_arcsec=round(cx * PIX, 2), cen_dy_arcsec=round(cy * PIX, 2)))
            fig, ax = plt.subplots(figsize=(3, 3.3), dpi=100)
            ax.imshow(np.clip(st, lo, hi), origin='lower', cmap='gray_r', vmin=lo, vmax=hi)
            ax.plot(c0 + ex_, c0 + ey, 'o', mfc='none', mec='r', ms=14, mew=1)
            ax.set_title(f'{name}  W2  {ep:.1f}', fontsize=7); ax.set_xticks([]); ax.set_yticks([])
            fig.tight_layout(); fig.canvas.draw()
            gif.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[..., :3])); plt.close(fig)
        gif[0].save(os.path.join(H, BDIR, f'{name}_w2.gif'), save_all=True, append_images=gif[1:], duration=500, loop=0)
        idx = [0, len(stacks) // 2, len(stacks) - 1]
        fig, ax = plt.subplots(1, 3, figsize=(7.5, 2.8), dpi=110)
        for a, i in zip(ax, idx):
            ep, st, _ = stacks[i]
            a.imshow(np.clip(st, lo, hi), origin='lower', cmap='gray_r', vmin=lo, vmax=hi)
            a.plot(c0 - pa * (ep - t0) / 1000 / PIX, c0 + pd * (ep - t0) / 1000 / PIX, 'o', mfc='none', mec='r', ms=14)
            a.set_title(f'{ep:.1f}', fontsize=8); a.set_xticks([]); a.set_yticks([])
        fig.suptitle(f'CWISE {name}: W2, 60" box, N up E left; red = CatWISE-predicted position', fontsize=8)
        fig.tight_layout(); fig.savefig(os.path.join(H, BDIR, f'{name}_w2.png')); plt.close(fig)
        print(name, len(stacks), 'visits', f'{stacks[0][0]:.1f}-{stacks[-1][0]:.1f}')
    if not rows:
        return
    p = os.path.join(H, BCSV)
    old = [r for r in csv.DictReader(open(p))] if os.path.exists(p) else []
    old = [r for r in old if r['name'] not in names]
    with open(p, 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(old + rows)


def fit(path):
    """Straight-line fit of the per-visit centroids (unweighted, error from the fit covariance) and of the CatWISE
    prediction, per object. Writes <path minus .csv>_motion.csv. 'moving' = measured motion > 5x its error;
    'agrees' = both components within 3 sigma of CatWISE."""
    from collections import defaultdict
    d = defaultdict(list)
    for r in csv.DictReader(open(path)):
        d[r['name']].append(r)
    out = []
    for n, rs in d.items():
        t = np.array([float(r['epoch']) for r in rs])
        g = lambda k: np.array([float(r[k]) if r[k] not in ('', 'nan') else np.nan for r in rs])
        px, py, cx, cy = g('pred_dx_arcsec'), g('pred_dy_arcsec'), g('cen_dx_arcsec'), g('cen_dy_arcsec')
        ok = np.isfinite(cx) & np.isfinite(cy)
        if ok.sum() < 6:
            continue
        (mx, _), vx = np.polyfit(t[ok], cx[ok], 1, cov=True); (my, _), vy = np.polyfit(t[ok], cy[ok], 1, cov=True)
        ex, ey = np.sqrt(vx[0, 0]), np.sqrt(vy[0, 0])
        qx, qy = np.polyfit(t, px, 1)[0], np.polyfit(t, py, 1)[0]
        out.append(dict(name=n, n_visits=int(ok.sum()),
                        pred_mux=round(1000 * qx), pred_muy=round(1000 * qy),
                        meas_mux=round(1000 * mx), meas_muy=round(1000 * my), err_mux=round(1000 * ex), err_muy=round(1000 * ey),
                        moving=bool(np.hypot(mx, my) > 5 * np.hypot(ex, ey)),
                        agrees=bool(abs(mx - qx) < 3 * ex and abs(my - qy) < 3 * ey)))
    o = path[:-4] + '_motion.csv'
    with open(o, 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)
    for r in out:
        print(r)
    print('wrote', o)


if __name__ == '__main__' and sys.argv[1:2] == ['--fit']:
    fit(sys.argv[2])
elif __name__ == '__main__':
    main(sys.argv[1:])
