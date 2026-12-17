"""Figure and data table for the discovery-note draft (docs/discovery_note_draft.md).

Panel (a): W2 vs W1-W2 for UltracoolSheet field dwarfs (grey, coloured by type) with the five candidates.
Panel (b): NEOWISE single-exposure proper motion vs CatWISE proper motion, for the five candidates, the
time-reversed control hits and the known-dwarf validation sample.
Writes results/highlat/followup/five_candidates.csv and docs/discovery_note_fig.png.
"""
import csv, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(ROOT, 'results', 'highlat')
SIX = {  # adopted photometric type (from W1-W2 and near-IR colours) and optical summary, from the vetting in the README.
    # J193713.96-551440.0 was dropped: it is in Schneider et al. 2026 (AJ 171, 341; Backyard Worlds), typed T4 at 35 pc.
    'J092328.77-195927.1': ('T5', 'LS DR10: z_AB 20.16, i-z 3.5, no g/r'),
    'J143327.65+092806.9': ('T3.5', 'LS DR10: z_AB 20.13, i-z 3.8, no g/r'),
    'J201201.07-062036.6': ('T3', 'PS1 y 20.1 only; no LS DR10 counterpart'),
    'J104731.52+820036.8': ('T4', 'PS1 z 21.0; LS DR9 z_AB 20.64, no g/r'),
    'J171615.68+340159.2': ('T3.5', 'PS1 z 21.6, y 19.6; LS DR9 z_AB 20.49 (extended fit)'),
}
DIST = {'J092328.77-195927.1': '27 (22-35)', 'J143327.65+092806.9': '38 (28-47)', 'J201201.07-062036.6': '46 (36-56)',
        'J193713.96-551440.0': '42 (33-51)', 'J104731.52+820036.8': '40 (33-55)', 'J171615.68+340159.2': '53 (39-64)'}


def fl(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return np.nan


def main():
    cand = {r['source_name']: r for r in csv.DictReader(open(os.path.join(H, 'candidates.csv')))}
    nw = {r['source_name']: r for r in csv.DictReader(open(os.path.join(H, 'neowise_track.csv')))}
    val = list(csv.DictReader(open(os.path.join(H, 'neowise_known_validation.csv'))))
    vhs = {r['name']: r for r in csv.DictReader(open(os.path.join(H, 'followup', 'six_vhs.csv')))}
    for r in csv.DictReader(open(os.path.join(H, 'followup', 'six_ukidss.csv'))):   # UKIDSS LAS (J1433 only)
        vhs[r['name']] = dict(J=r['J'], Ks=r['K'], src='UKIDSS LAS 2008.3')

    rows = []
    for n, (spt, zinfo) in SIX.items():
        c, w, v = cand[n], nw[n], vhs.get(n, {})
        rows.append(dict(
            name='CWISE ' + n, ra_2015_9=round(fl(c['ra_pm']), 5), dec_2015_9=round(fl(c['dec_pm']), 5),
            W1=c['w1mpro_pm'], W2=c['w2mpro_pm'], W1_W2=round(fl(c['w1w2']), 2), AllWISE_W1_W2=round(fl(c['aw_w1w2']), 2),
            pm_catwise=f"({fl(c['pmra']) * 1000:.0f}, {fl(c['pmdec']) * 1000:.0f}) +- ({fl(c['sigpmra']) * 1000:.0f}, {fl(c['sigpmdec']) * 1000:.0f})",
            pm_neowise=f"({fl(w['nw_pmra']) * 1000:.0f}, {fl(w['nw_pmdec']) * 1000:.0f}) +- ({fl(w['e_pmra']) * 1000:.0f}, {fl(w['e_pmdec']) * 1000:.0f})",
            J_nir=v.get('J', ''), K_nir=v.get('Ks', ''), nir_source=v.get('src', 'VHS' if v.get('J') else 'none'), z_optical=zinfo, spt_phot=spt, d_phot_pc=DIST[n]))
    with open(os.path.join(H, 'followup', 'five_candidates.csv'), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, list(rows[0])); wr.writeheader(); wr.writerows(rows)

    # --- figure
    u = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'ucs', 'main_in_progress.csv'), encoding='utf-8', errors='replace')))
    spt = np.array([fl(x['sptnum_formula']) for x in u]); w1 = np.array([fl(x['W1']) for x in u]); w2 = np.array([fl(x['W2']) for x in u])
    m = np.isfinite(spt) & np.isfinite(w1) & np.isfinite(w2) & (spt >= 15)
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.3))
    sc = ax[0].scatter(w1[m] - w2[m], w2[m], c=spt[m], s=5, cmap='viridis', alpha=0.6, vmin=15, vmax=32)
    cb = fig.colorbar(sc, ax=ax[0], pad=0.01); cb.set_label('spectral type (L5=15, T0=20, Y0=30)')
    for n in SIX:
        c = cand[n]
        ax[0].plot(fl(c['w1w2']), fl(c['w2mpro_pm']), '*', ms=14, mfc='red', mec='k')
    ax[0].set_xlim(-0.2, 4.0); ax[0].set_ylim(16.0, 9.0)
    ax[0].set_xlabel('W1 - W2 (CatWISE)'); ax[0].set_ylabel('W2'); ax[0].set_title('(a) UltracoolSheet dwarfs (dots) and the five candidates (stars)', fontsize=9)

    def mu(r, a, b):
        return np.hypot(fl(r[a]), fl(r[b]))
    for r in nw.values():
        if r['kind'] == 'control' and np.isfinite(fl(r['nw_pmra'])):
            ax[1].errorbar(mu(r, 'cw_pmra', 'cw_pmdec'), mu(r, 'nw_pmra', 'nw_pmdec'), yerr=np.hypot(fl(r['e_pmra']), fl(r['e_pmdec'])),
                           fmt='s', color='0.6', ms=4, lw=0.6)
    for r in val:
        if np.isfinite(fl(r['nw_pmra'])):
            ax[1].errorbar(mu(r, 'cw_pmra', 'cw_pmdec'), mu(r, 'nw_pmra', 'nw_pmdec'), yerr=np.hypot(fl(r['e_pmra']), fl(r['e_pmdec'])),
                           fmt='o', color='tab:blue', ms=4, lw=0.6)
    for n in SIX:
        r = nw[n]
        ax[1].errorbar(mu(r, 'cw_pmra', 'cw_pmdec'), mu(r, 'nw_pmra', 'nw_pmdec'), yerr=np.hypot(fl(r['e_pmra']), fl(r['e_pmdec'])),
                       fmt='*', color='red', mec='k', ms=12, lw=0.8)
    ax[1].plot([0, 1.1], [0, 1.1], 'k:', lw=0.8)
    ax[1].plot([], [], 's', color='0.6', label='time-reversed control hits')
    ax[1].plot([], [], 'o', color='tab:blue', label='known T/Y dwarfs (validation)')
    ax[1].plot([], [], '*', color='red', mec='k', ms=10, label='candidates')
    ax[1].legend(fontsize=8, loc='upper left')
    ax[1].set_xlim(0, 1.1); ax[1].set_ylim(-0.05, 1.1)
    ax[1].set_xlabel('total proper motion, CatWISE (arcsec/yr)'); ax[1].set_ylabel('NEOWISE single-exposure fit (arcsec/yr)')
    ax[1].set_title('(b) Third-epoch test: real movers lie on the 1:1 line', fontsize=9)
    fig.tight_layout()
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    fig.savefig(os.path.join(ROOT, 'docs', 'discovery_note_fig.png'), dpi=150)
    print('wrote figure and', len(rows), 'rows')


if __name__ == '__main__':
    main()
