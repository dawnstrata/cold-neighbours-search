# DRAFT: Five new T-dwarf candidates within ~55 pc, confirmed at three or more epochs with time-reversed controls

*Draft Research Note (RNAAS format, ≤ 1,000 words, one figure). Status as of 2026-12-17: **not submitted**. The
objects are candidates until near-infrared spectra are taken. Every number comes from code in this repository: the
table from [`src/note_figure.py`](../src/note_figure.py), via `results/highlat/followup/five_candidates.csv`.*

**Craig R. Walton** (ORCID [0000-0003-2659-644X](https://orcid.org/0000-0003-2659-644X))  
Trinity College & Institute of Astronomy, University of Cambridge, UK

---

### Summary

We report five uncatalogued T-dwarf candidates at estimated distances of 27–53 pc, found in a CatWISE2020 search for
fast red movers.
- Each candidate's motion is confirmed by an independent earlier epoch (AllWISE) and by a refit from NEOWISE single
  exposures. Time-reversed controls pass neither test.
- Near-infrared (VHS, UKIDSS) and optical (Pan-STARRS1, Legacy Surveys) photometry give photometric types T3–T5.
- The two strongest candidates have a fourth epoch, or a full optical and near-infrared colour set typical of T
  dwarfs:
  - **CWISE J092328.77−195927.1** (≈T5, ≈27 pc): VHS J−Ks = −0.09; DECam i−z = 3.5.
  - **CWISE J143327.65+092806.9** (≈T3.5, ≈38 pc): UKIDSS detects it in 2008 at its motion-predicted position, and
    UKIDSS's own proper motion agrees; Y−J = 1.22, J−K = 0.23, i−z ≈ 3.8.

### Method

We streamed CatWISE2020 (Marocco et al. 2021) over the 34,089 deg² at |b| > 10° for sources with W1−W2 > 1, total
proper motion > 0.2″/yr, motion S/N > 4 and W2 S/N > 8. Quality cuts keep 9,193 sources.

Each source was moved back along its CatWISE motion to the AllWISE epoch (Cutri et al. 2013), and AllWISE was
searched there. A match requires similar W2, a red colour, no artefact flags, and a measurably resolved motion. The
identical test at the *time-reversed* position is the false-alarm control: **378 sources are confirmed, against 14
control hits**. Blind recovery of known T/Y dwarfs in the targeted population is 167/220 (76%).

**Novelty.** We checked, in turn:
1. SIMBAD, at positions sampled along the whole track back to 1998.
2. 27 VizieR brown-dwarf and high-proper-motion discovery tables.
3. The UltracoolSheet (Best et al., v2.0, July 2025), and the SIMPLE archive database (3,632 sources, April 2026), which
   recovers both known T dwarfs used as controls.
4. The 3,086 motion-confirmed L/T discoveries of Backyard Worlds (Schneider et al. 2026; their machine-readable
   table).
5. The 978 T/Y dwarfs tabulated in the SPHEREx search of Cepeda-Arroita & Rebolo (2026).
6. An all-VizieR cone search.

These steps matter. A very red mover, CWISE J204928.79−443146.9, is the known T7 WISEA J204928.59−443143.9 (Tinney
et al. 2018). It is in the UltracoolSheet, but not in SIMBAD or in the VizieR tables we checked. A sixth candidate,
CWISE J193713.96−551440.0, is in Schneider et al. (2026), typed T4 at 35 pc. That agrees with our independent
estimate of ≈T3 at ≈42 pc.

**Third epoch.** For the movers that survived novelty, we refitted the motion from NEOWISE-R single-exposure
detections, 2014–2024 (Mainzer et al. 2014). This extends the baseline five years past CatWISE and uses different
measurements. A source passes if its NEOWISE motion is > 3σ from zero and within 3σ of CatWISE.
- **8 of 31 movers pass; 0 of 14 control hits pass** (Figure 1b).
- The test is ~80% efficient: 12 of 15 known T/Y dwarfs of similar W2 pass.
- Of the 8, two are now known, as above, and one (J2344−1731) is blended with a background Gaia star.

### Results

| CWISE designation | W2 | W1−W2 | μ CatWISE (mas/yr)¹ | μ NEOWISE (mas/yr)¹ | J, K | optical | phot. type | d (pc) |
|---|---|---|---|---|---|---|---|---|
| J092328.77−195927.1 | 14.80 | 1.38 | (−174, +170) ± 21 | (−138, +170) ± 20 | 17.05, 17.14 (VHS) | z 20.16, i−z 3.5 | T5 | 27 (22–35) |
| J143327.65+092806.9 | 14.84 | 1.11 | (−230, +13) ± 20 | (−195, +26) ± 20 | 16.78, 16.55 (UKIDSS) | z 20.13, i−z ≈ 3.8 | T3.5 | 38 (28–47) |
| J104731.52+820036.8 | 15.44 | 1.26 | (−177, −147) ± 27 | (−204, −196) ± 38 | — | z 20.64, no g/r | T4 | 40 (33–55) |
| J201201.07−062036.6 | 15.23 | 1.37 | (−134, −264) ± 34 | (−108, −301) ± 74 | 17.87, 17.17 (VHS) | y-only (PS1) | T3 | 46 (36–56) |
| J171615.68+340159.2 | 15.54 | 1.09 | (−94, +258) ± 28 | (−144, +284) ± 45 | — | z 20.49 (extended fit) | T3.5 | 53 (39–64) |

¹ (μα*, μδ) ± the mean of the two component errors. Optical magnitudes are AB, from Legacy Surveys DR9/DR10 (Dey et
al. 2019); near-infrared magnitudes are Vega.

**Fourth epoch for J1433+0928.** UKIDSS LAS (Lawrence et al. 2007) detects it in 2008.3, 0.1″ from its
CatWISE-propagated position. The UKIDSS catalogue proper motion is (−204, +29) mas/yr, independent of WISE.

**Photometric types.** They come from W1−W2 and, where available, J−K. Both are calibrated on UltracoolSheet field
dwarfs. W1−W2 can overestimate the type at faint W1: J2049−4431 gives T9 against its published T7.3.

**Distances.** They use the median M_W2 of UltracoolSheet field dwarfs with parallaxes, within ±1 subtype.
Tangential velocities are 30–67 km/s, typical of the thin disc.

**Wide companions.** A Gaia DR3 search out to 1° (Gaia Collaboration 2023) finds no co-moving star within 10⁴ au.

**Ranking and caveats.**
- J0923−1959 and J1433+0928 are strong.
- J1047+8200 is good, but has no near-infrared photometry.
- J2012−0620 is weaker: it is extended in VHS, its J−Ks = 0.70 is redder than its W1−W2 type implies, and it has no
  Legacy Surveys DR10 counterpart. It may be a blend.
- J1716+3401 is fitted as extended in Legacy Surveys.
- All five need near-infrared spectra; J0923−1959 is the priority.

### Novelty statement

As of 2026-12-17, none of the five is in:
- SIMBAD;
- the UltracoolSheet v2.0;
- the SIMPLE brown-dwarf archive;
- 27 brown-dwarf or high-proper-motion VizieR tables;
- the Backyard Worlds 2026 discovery table (3,086 objects);
- the SPHEREx T/Y tables of Cepeda-Arroita & Rebolo (2026).

The SPHEREx search requires W1−W2 ≥ 1.5, which all five fall below. A web search under the full and short
designations found nothing. The all-VizieR cone search (5″) returns only generic surveys for J0923−1959. It is weak evidence, however: run on
the known T7 J2049−4431 as a control, it also returns no brown-dwarf catalogue. Before submission, a final manual
check of recent arXiv listings and the SIMPLE archive is still needed.

### Figure 1

![Figure 1](discovery_note_fig.png)

**(a)** W2 against W1−W2 for UltracoolSheet dwarfs (coloured by spectral type) and the five candidates (stars).
**(b)** Total proper motion refitted from NEOWISE single exposures against CatWISE. Shown are the candidates (red),
known T/Y dwarfs of similar brightness (blue) and the time-reversed control hits (grey). Real movers lie on the 1:1
line; the control hits cluster near zero.

### Data and code

All data are public:
- CatWISE2020, AllWISE, NEOWISE-R and Gaia DR3 via IRSA;
- VHS via the ESO catalogue facility;
- UKIDSS DR11 and Legacy Surveys DR10 via NOIRLab Astro Data Lab;
- Pan-STARRS1 via MAST;
- the UltracoolSheet via Zenodo (record 15802304).

Code and every intermediate table are at https://github.com/dawnstrata/cold-neighbours-search (MIT / CC BY 4.0).
The analysis was carried out with the assistance of Claude Code (Anthropic).

### References

- Best, W. M. J., Dupuy, T. J., Liu, M. C., et al. 2025, The UltracoolSheet v2.0, Zenodo, doi:10.5281/zenodo.15802304
- Cepeda-Arroita, R., & Rebolo, R. 2026, arXiv:2611.37777
- Chambers, K. C., et al. 2016, arXiv:1612.05560
- Cutri, R. M., et al. 2013, Explanatory Supplement to the AllWISE Data Release Products
- Dey, A., et al. 2019, AJ, 157, 168
- Gaia Collaboration, Vallenari, A., et al. 2023, A&A, 674, A1
- Lawrence, A., et al. 2007, MNRAS, 379, 1599
- Mainzer, A., et al. 2014, ApJ, 792, 30
- Marocco, F., et al. 2021, ApJS, 253, 8
- McMahon, R. G., et al. 2013, The Messenger, 154, 35
- Schneider, A. C., et al. 2026, AJ, 171, 341 (arXiv:2604.01323)
- Tinney, C. G., Kirkpatrick, J. D., Faherty, J. K., et al. 2018, ApJS, 236, 28
