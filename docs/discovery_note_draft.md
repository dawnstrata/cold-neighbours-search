# DRAFT: Six new T-dwarf candidates within ~50 pc, confirmed at three WISE epochs with time-reversed controls

*Draft Research Note (RNAAS format, ≤ 1,000 words, one figure). Status as of 2026-12-17: **not submitted**. The
claims are candidates pending spectroscopy. Every number here is produced by code in this repository: the table by
[`src/note_figure.py`](../src/note_figure.py), from `results/highlat/`.*

**Craig Walton** (ORCID [0000-0003-2659-644X](https://orcid.org/0000-0003-2659-644X)) — affiliation to be added

---

### Abstract-length summary

We report six previously uncatalogued T-dwarf candidates at estimated distances of 27–53 pc. They come from a
CatWISE2020 search for fast red movers. Each candidate's motion is confirmed by an independent earlier epoch
(AllWISE) and by a third, independent refit from NEOWISE single exposures. The search calibrates its false alarms
with *time-reversed* controls, which pass neither test. Near-infrared (VHS) and optical (Pan-STARRS1, Legacy Surveys)
photometry give photometric types T3–T5.

### Method

We streamed CatWISE2020 (Marocco et al. 2021) over the 34,089 deg² at |b| > 10° for sources with W1−W2 > 1, total
proper motion > 0.2″/yr, motion S/N > 4 and W2 S/N > 8. Quality cuts keep 9,193 sources.

Each source was moved back along its CatWISE motion to the AllWISE epoch (Cutri et al. 2013), and AllWISE was
searched there. A match requires similar W2, a red colour, no artefact flags, and a measurably resolved motion. The
identical test at the *time-reversed* position is the false-alarm control: **378 sources are confirmed, against 14
control hits**. Blind recovery of known T/Y dwarfs in the targeted population is 167/220 (76%).

Novelty was checked in this order:
1. SIMBAD, at positions sampled along the whole track back to 1998.
2. 27 VizieR brown-dwarf and high-proper-motion discovery tables.
3. The UltracoolSheet (Best et al., v2.0, 2025).
4. An all-VizieR cone search.

The UltracoolSheet step matters. An apparently new, very red mover found by this search, CWISE J204928.79−443146.9,
is in fact the T7 dwarf WISEA J204928.59−443143.9 (Tinney et al. 2018). It is listed in the UltracoolSheet but not in
SIMBAD or in the VizieR tables we searched.

For the 31 movers that remained, we refitted the motion from NEOWISE-R single-exposure detections, 2014–2024
(Mainzer et al. 2014). This extends the baseline five years past CatWISE and uses different measurements. A source
passes if its NEOWISE motion is > 3σ from zero and within 3σ of CatWISE.
- **8 of 31 movers pass; 0 of 14 control hits pass** (Figure 1b).
- The test is ~80% efficient: 12 of 15 known T/Y dwarfs of similar W2 pass.
- Of the 8, one is J2049−4431 (known) and one (J2344−1731) is blended with a background Gaia star. That leaves the
  six candidates below.

### Results

| CWISE designation | W2 | W1−W2 | μ CatWISE (mas/yr)¹ | μ NEOWISE (mas/yr)¹ | J, Ks (VHS) | optical | phot. type | d (pc) |
|---|---|---|---|---|---|---|---|---|
| J092328.77−195927.1 | 14.80 | 1.38 | (−174, +170) ± 21 | (−138, +170) ± 20 | 17.05, 17.14 | z-only (PS1, LS) | T5 | 27 (22–35) |
| J143327.65+092806.9 | 14.84 | 1.11 | (−230, +13) ± 20 | (−195, +26) ± 20 | — | z-only (PS1, LS) | T3.5 | 38 (28–47) |
| J201201.07−062036.6 | 15.23 | 1.37 | (−134, −264) ± 34 | (−108, −301) ± 75 | 17.87, 17.17 | y-only (PS1) | T3 | 46 (36–56) |
| J193713.96−551440.0 | 15.03 | 1.14 | (+159, −156) ± 22 | (+96, −127) ± 35 | 17.10, 16.63 | — | T3 | 42 (33–51) |
| J104731.52+820036.8 | 15.44 | 1.26 | (−177, −147) ± 27 | (−204, −196) ± 38 | — | z-only (PS1, LS) | T4 | 40 (33–55) |
| J171615.68+340159.2 | 15.54 | 1.09 | (−94, +258) ± 28 | (−144, +284) ± 45 | — | z-only (LS, extended fit) | T3.5 | 53 (39–64) |

¹ (μα*, μδ) ± the mean of the two component errors; exact errors are in `results/highlat/followup/six_candidates.csv`.

**Photometric types.** They come from W1−W2 and, where VHS is available, J−Ks. Both are calibrated on UltracoolSheet
field dwarfs. J−W2 is degenerate across the L/T transition, so we do not use it. W1−W2 may overestimate the type by
up to two subtypes at faint W1: J2049−4431 gives T9 from W1−W2 against its published T7.3.

**Distances.** They use the median M_W2 of UltracoolSheet field dwarfs with parallaxes, within ±1 subtype. Tangential
velocities are 30–67 km/s, typical of the thin disc.

**Counterparts on the track.**
- VHS (McMahon et al. 2013) detects J0923−1959, J2012−0620 and J1937−5514 within 0.4″ of their motion-propagated
  positions.
- J0923−1959 has J−Ks = −0.09, characteristic of mid-T dwarfs.
- Four candidates are z-band-only point sources in Pan-STARRS1 (Chambers et al. 2016) and/or Legacy Surveys DR9 (Dey
  et al. 2019), with no g or r detection. That is the expected T-dwarf optical dropout.
- None has a Gaia DR3 counterpart.

**Wide companions.** A search out to 1° (Gaia DR3; Gaia Collaboration 2023) finds no co-moving star within 10⁴ au
of any candidate. The nearest loose match is a G = 11.6 star 11′ from J1937−5514, at about 35,000 au, with ϖ = 18.9
mas and Δμ = 41 mas/yr. It is not significant against the reversed-motion control.

**Caveats.**
- J2012−0620 is classed as extended in VHS, and its J−Ks = 0.70 is redder than the W1−W2 type implies; it may be a
  blend or an earlier L/T-transition object.
- J1716+3401 is fitted as extended in Legacy Surveys.
- All six need near-infrared spectra. J0923−1959, the nearest at ~27 pc, is the priority.

### Novelty statement

As of 2026-12-17, none of the six is in SIMBAD, the UltracoolSheet v2.0 (released 2025-07), or any of 27 brown-dwarf or
high-proper-motion VizieR tables. An all-VizieR cone search (5″) has so far completed only for J0923−1959, which
returns only generic surveys (AllWISE, Pan-STARRS1, a WISE-colour AGN-candidate list). The other five are pending,
because the CfA VizieR mirror was timing out. A web search under the short and
full designations also found nothing. Discoveries published after mid-2025 may not yet be in these compilations. A
final check of recent arXiv listings is required before submission.

### Figure 1

![Figure 1](discovery_note_fig.png)

**(a)** W2 against W1−W2 for UltracoolSheet dwarfs (coloured by spectral type) and the six candidates (stars).
**(b)** Total proper motion refitted from NEOWISE single exposures against CatWISE. Shown are the candidates (red),
known T/Y dwarfs of similar brightness (blue) and the time-reversed control hits (grey). Real movers lie on the 1:1
line; the control hits cluster near zero.

### Data and code

All data are public: CatWISE2020, AllWISE, NEOWISE-R and Gaia DR3 via IRSA; VHS via the ESO catalogue facility;
Pan-STARRS1 via MAST; Legacy Surveys DR9; the UltracoolSheet via Zenodo (record 15802304). Code and every
intermediate table are at https://github.com/dawnstrata/cold-neighbours-search (MIT / CC BY 4.0). The analysis was
carried out with the assistance of Claude Code (Anthropic).

### References

- Best, W. M. J., Dupuy, T. J., Liu, M. C., et al. 2024–25, The UltracoolSheet, Zenodo, doi:10.5281/zenodo.15802304
- Chambers, K. C., et al. 2016, arXiv:1612.05560
- Cutri, R. M., et al. 2013, Explanatory Supplement to the AllWISE Data Release Products
- Dey, A., et al. 2019, AJ, 157, 168
- Gaia Collaboration, Vallenari, A., et al. 2023, A&A, 674, A1
- Mainzer, A., et al. 2014, ApJ, 792, 30
- Marocco, F., et al. 2021, ApJS, 253, 8
- McMahon, R. G., et al. 2013, The Messenger, 154, 35
- Tinney, C. G., Kirkpatrick, J. D., Faherty, J. K., et al. 2018, ApJS, 236, 28
