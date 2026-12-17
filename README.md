# Cold neighbours hiding in the Galactic plane: a CatWISE search for nearby brown dwarfs, with time-reversed controls

A streamed search of **CatWISE2020** motions for nearby, cold brown dwarfs (T and Y dwarfs within ~50 pc) in the
crowded Galactic plane (|b| < 10°). That is where the solar neighbourhood census is least complete. Every
apparent fast, red mover is tested against an **independent earlier epoch** (AllWISE, 2010). The identical test is
applied at the **time-reversed** position as a false-alarm control. Known dwarfs are used only afterwards, to
measure blind recovery. Null and negative results are reported as results.

![summary](results/summary.png)

**Status as of 2026-12-17.** First full pass of the plane, plus the whole sky at |b| > 10°. Headline: five plausible new T dwarfs at 27–53 pc, each confirmed at three or more epochs. The two strongest are CWISE J092328.77−195927.1 (≈T5, ≈27 pc) and CWISE J143327.65+092806.9 (≈T3.5, ≈38 pc). The very red mover CWISE J204928.79−443146.9, briefly reported here as a new candidate, turned out to be a known T7 (Tinney et al. 2018); see the correction below. The plane candidates did *not* survive the NEOWISE test (see *Away from the plane*). Machine-readable totals are in
[`results/summary.json`](results/summary.json).

- **Area:** the whole band |b| < 10°, **7,160 deg²**, streamed as 184 HEALPix tiles (nside 8; 9,900 deg² including the parts of edge tiles outside the band). 301,297 CatWISE rows passed
  the loose server-side cuts (W1−W2 > 1, motion > 0.2″/yr, motion S/N > 4, W2 S/N > 8). Only those rows were
  stored: 59 MB.
- **Quality cuts:** 71,470 sources. Almost all are crowding and nebular artefacts, which is why the epoch test
  matters.
- **Two-epoch confirmation:** motion is confirmed by AllWISE for **30** sources. The time-reversed control gives
  **3** chance confirmations.
- **Blind recovery:** **12 of the 16** known T/Y dwarfs that the selection targets (W2 < 15.6, W1−W2 > 1,
  motion > 0.3″/yr) inside the searched area were recovered, among them a Y0 (WISE J071322.55−291751.9), several
  T8–T9, the companion HD 65486B and the T subdwarf WISE J062316.17+071511.4. In all, 20 of the 30
  confirmed movers are known ultracool or low-mass dwarfs.
- **Not in SIMBAD: 8 two-epoch-confirmed movers**, plus 2 with an unrelated SIMBAD object nearby (a submm clump,
  a radio source). The control predicts about 3 chance confirmations, so **some, but not all, are expected to be
  real movers.** None is a confirmed brown dwarf: each needs a near-infrared spectrum and a parallax. See the
  candidate list below.
- **Results disproved during vetting** (kept here as lessons):
  - **An apparent Y dwarf** (W1−W2 = 3.8, 1.9″/yr): a diffraction-spike artefact. Its 2010 counterpart is blue and
    flagged.
  - **An apparent T dwarf at 4 pc** (W2 = 10.6, 5.2″/yr): a dusty source. It is extended and very bright at 12
    and 22 μm (W2−W3 = 5.6), with no 2MASS detection on its track.
  - **Four "hypervelocity" movers within 1.3° of Cassiopeia A:** the supernova remnant's infrared light echoes,
    rediscovered blind as a swarm of hundreds of apparent movers.

## Plane candidates (two-epoch confirmed, not in SIMBAD)

> **Update 2026-12-17:** none of these 8 is confirmed by the NEOWISE single-exposure test (see *Away from the plane*). Treat them as probable blends unless deeper imaging says otherwise.

Ranked by photometric distance, which uses W2 and W1−W2 fitted to SIMBAD L5–Y dwarfs with parallaxes (scatter
≈ 0.6–0.8 mag). "PS1 track" means Pan-STARRS1 has an object on the predicted 2010–2014 track. For slow movers that
test cannot tell motion from a stationary blend. "2MASS/Gaia track": none of these candidates is seen there.

| CatWISE source | b | W2 | W1−W2 | μ (″/yr) | d_phot (pc) | v_tan (km/s) | PS1 track | note |
|---|---|---|---|---|---|---|---|---|
| J073557.42−240443.9 | −1.67 | 13.35 | 1.55 | 0.44 | 14 | 30 | no | best candidate if real; a T5 at 14 pc should be y ≈ 18, so the PS1 non-detection needs explaining (extinction?) |
| J204655.63+301322.5 | −8.15 | 14.88 | 1.89 | 1.86 | 24 | 215 | no | fast; thick disc/halo speed, or a subdwarf |
| J045552.61+514024.0 | +5.22 | 15.33 | 1.63 | 2.37 | 34 | 385 | no | AllWISE fitted its own large motion (two components); possible T subdwarf |
| J064631.85+005510.9 | −0.67 | 15.11 | 1.07 | 0.34 | 42 | 69 | blend? | slow; W1−W2 near the cut |
| J015224.83+550910.4 | −6.69 | 15.49 | 1.31 | 0.34 | 44 | 70 | no | |
| J065640.37−140647.3 | −5.25 | 15.26 | 1.09 | 0.25 | 45 | 53 | y-only object on track | slow |
| J073659.44−194732.5 | +0.63 | 15.14 | 1.00 | 0.46 | 45 | 97 | no | W1−W2 at the cut |
| J061013.28+080709.8 | −5.35 | 15.43 | 1.15 | 0.42 | 47 | 92 | no | |
| J195901.12+290127.4 | −0.28 | 13.00 | 1.80 | 0.21 | 11 | 11 | blend? | 3.7″ from a Hi-GAL submm clump: probably a YSO |
| J033437.28+583549.2 | +2.19 | 15.21 | 1.12 | 0.91 | 43 | 185 | no | 12.6″ from an NVSS radio source (unrelated?) |

The full table, with all intermediate flags, is in [`results/candidates.csv`](results/candidates.csv). The 3
control hits are in [`results/control_hits.csv`](results/control_hits.csv).
[`results/track_check.csv`](results/track_check.csv) holds the 2MASS and Gaia checks and
[`results/ps1_track.csv`](results/ps1_track.csv) the Pan-STARRS check.

**Novelty caveat.** Novelty was checked against SIMBAD only: a 15″ cone at the CatWISE position and at the J2000
back-propagated position. Many Backyard Worlds and CatWISE discoveries are not yet in SIMBAD. Before following any
candidate up, check the published discovery lists (e.g. Meisner et al. 2020; Kirkpatrick et al. 2021, 2024;
Backyard Worlds papers) and the UltracoolSheet.

**Literature cross-check (`src/vizier_any.py`, `src/bd_lists.py`).** An earlier version of this section was wrong,
and is withdrawn. The VizieR ASU output prints a header for every catalogue it examines, including empty ones, and
the first parser counted those headers as matches. Both scripts now count a catalogue only if it returns data rows.
- `src/bd_lists.py` cone-searches 27 brown-dwarf and high-proper-motion discovery tables, among them Backyard Worlds,
  CatWISE, the DES L/T lists and the 2025 *A&A* 695, A195 list of new high-proper-motion objects. It searches at the
  CatWISE position and at the J2000 position. **None of the 8 plane candidates is in any of them.**
- The corrected all-VizieR search finds only generic surveys (VPHAS+, TIC, Gaia RGB tables) near the 6 candidates
  where the query worked. For the other 4 it timed out again.
- The "GCNS/Kervella near J073659" loose end was a parser artefact.

## Wide companions: Gaia co-moving primaries for every mover (`src/cpm_scan.py`)

All 71,470 quality-cut movers in the plane were searched for a Gaia DR3 star that shares their motion. The criteria
were:
- within 0.1°, and less than 10⁴ au at the Gaia parallax;
- ϖ > 2 mas, with ϖ/σ > 5;
- PM matching within max(3σ, 15 %, 20 mas/yr);
- M_W2 at that parallax within 2 mag of the colour-predicted value.

The control repeats the search with each mover's motion reversed. Results are in `results/cpm_scan_plane.csv`.

| | pairs | best Δμ (mas/yr) |
|---|---|---|
| forward | 7 movers (incl. one self-match: WISE J1928+2356 is itself in Gaia, ϖ = 146 mas) | 11.5 |
| reversed control | 4 movers | 56.9 |

The tightest forward pairs are both known, and were recovered blind:
- **CWISE J005559.92+594744.3 (T8) + LSPM J0055+5948 (DC white dwarf)**, separated by 18″ = 411 au at 22.8 pc,
  Δμ = 11.5 mas/yr. A rare benchmark: a cold brown dwarf with a white dwarf companion that dates it.
- **HD 65486B + HD 65486**, Δμ = 34 mas/yr.

The rest are as loose as the control (Δμ ≥ 59 mas/yr). One case, J171512.20−263422.3, lies 163″ from 36 Oph
(G = 4.8). It is most likely a WISE artefact of that bright star, and artefacts move with their star. **No new
co-moving pair.**

## Away from the plane: the same search over |b| > 10° (`results/highlat/`)

The whole method was run unchanged on the rest of the sky (`CNS_MINB=10 CNS_MAXB=91 CNS_RES=results/highlat`). That
is 768 tiles and 34,089 deg². The census of nearby brown dwarfs is far more complete there, so the run mainly tests
the method. It is also a chance to find what earlier searches missed.

| | plane (\|b\| < 10°) | high latitude (\|b\| > 10°) |
|---|---|---|
| area (deg²) | 7,160 | 34,089 |
| quality-cut movers | 71,470 | 9,193 |
| AllWISE-confirmed (forward) | 30 | **378** |
| time-reversed control | 3 | **14** |
| blind recovery of targeted known T/Y dwarfs | 12/16 (75 %) | **167/220 (76 %)** |
| confirmed movers that are known UCDs | 20 | 307 |
| not in SIMBAD | 8 | 65 (control: 13) |
| ... and not in 27 BD/high-PM discovery tables | 8 | **31** |
| ... and not in the UltracoolSheet | 8 | **30** |

Of the 65 confirmed movers not in SIMBAD, **34 are already published**. Most are in the 2025 *A&A* 695, A195 list of
new high-proper-motion objects, Backyard Worlds (*AJ* 168, 211) or the DES L/T lists. SIMBAD alone badly
overstates novelty at high latitude. The 31 left are mostly W1−W2 = 1.0–1.6 (early/mid T or late L, if real), at
the rate the control predicts for chance confirmations.

**Correction (2026-12-17): CWISE J204928.79−443146.9 is *not* new.** For a few hours this README presented it as
the search's best new candidate. A cross-match with the **UltracoolSheet** (Best, Dupuy, Liu et al., v2, Zenodo
15802304) shows it is the known dwarf **WISEA J204928.59−443143.9**. It was discovered by **Tinney et al. (2018, ApJS
236, 28)** in a WISE methane-imaging survey and typed **T7.3** (methane-colour type), at a photometric distance of
25 ± 4 pc. SIMBAD does not list it, and the Tinney et al. table was not among the 27 discovery tables checked, so
every novelty test missed it. It is therefore a **blind recovery of a known late-T dwarf**. The measurements below
stay as a worked example of the vetting chain: every independent test gave the right answer about what the object
*is*; only the novelty check was incomplete. The UltracoolSheet is now part of the novelty check
(`src/ucs_check.py`). None of the other uncatalogued movers is in it.

<details><summary>Measurements of J2049−4431 (recovered known T7)</summary>

| | value |
|---|---|
| position (CatWISE, epoch 2015.9) | 312.36991, −44.52963 (l = 356.1°, b = −39.2°) |
| W2 | 15.33 ± 0.03 |
| W1−W2 | **3.42** (CatWISE; W1 S/N 4.6), **> 3.3** (AllWISE, W1 an upper limit), **2.76** (Legacy Surveys forced unWISE photometry, W1 S/N 7). The range 2.8–3.4 spans T9 to Y |
| motion | 0.71″/yr (μα* = +396, μδ = −593 mas/yr; σ ≈ 50 mas/yr), χ² of fit ≈ 0.7 / 0.05 |
| AllWISE 2010 counterpart | J204928.59−443143.9, **0.15″** from the back-propagated position (tolerance 1.26″) |
| distance | **~20 pc (16–27 pc, 1σ)** from the M_W2 of the 82 parallax-measured dwarfs with CatWISE W1−W2 = 2.7–3.5 (mostly T8–T9, some Y0–Y1); v_tan ≈ 65 km/s |
| NEOWISE single exposures (independent check) | 20 detections (W2 S/N ≥ 3), 2014.8–2023.8, extending 5 yr past the CatWISE baseline: μα* = **+0.48 ± 0.09**, μδ = **−0.57 ± 0.09** ″/yr, agreeing with CatWISE and > 7σ from zero (`followup/`) |
| Legacy Surveys DR9 (DECam, 2013–2017) | **point source at 1.5″, offset exactly along the WISE motion vector** (+0.92″, −1.22″, as expected ~2 yr after 2015.9). **z_AB = 22.79 (S/N 12); r > 25.0 and g > 25.3 (5σ)**, so r − z > 2.2: an optical dropout, as for a very late T/Y dwarf and not an AGN (`followup/`) |
| 2MASS, Gaia DR3, Pan-STARRS on the track | nothing, as expected for a Y/late-T dwarf |
| SIMBAD, 27 BD/high-PM tables, web search | nothing found; **but it is in the UltracoolSheet (Tinney et al. 2018, T7.3)** |

W1−W2 ≈ 2.8–3.4 is the colour of the very latest T dwarfs and the Y dwarfs (≲ 500 K). The time-reversed control never gets
above W1−W2 = 2.2 at high latitude, and its two reddest hits are in Taurus and Perseus, i.e. young stellar
objects. z − W2 ≈ 7.5 (AB−Vega) and the optical dropout fit a
spectral type of about T8–Y0; known dwarfs with this CatWISE colour are mostly T8–T9. The published methane-imaging
type is T7.3; the redder WISE colour may point to a slightly later type, which a near-IR spectrum would settle. VizieR also lists it in the Assef et al. (2018) R90 WISE AGN candidate catalogue.
That catalogue is selected on WISE colour alone, so it says nothing against a brown dwarf.

</details>

Other red, uncatalogued movers (W1−W2 > 1.8): J021322.97+383204.1 (2.23, but Pan-STARRS has an object on its
*time-reversed* track: suspicious) and J162606.52−231126.9 (1.90, in ρ Oph, so probably a YSO). Full list:
`results/highlat/candidates.csv` (status `not in SIMBAD`) joined with `bd_lists.csv`, `ps1_track.csv` and
`track_check.csv`.

**Third epoch: NEOWISE single exposures (`src/neowise_track.py`, `neowise_track.csv`).** Each uncatalogued mover
and each control hit is refitted from NEOWISE-R single-exposure detections (2014–2024, W2 S/N ≥ 3). The track is
clipped at 4″, starting from the CatWISE solution. A source passes only if it moves at > 3σ and agrees with CatWISE
within 3σ.

| | moves, agrees with CatWISE | no significant motion | disagrees / too few detections |
|---|---|---|---|
| high-latitude uncatalogued movers (31) | **8** | 19 | 0 / 4 |
| high-latitude control hits (14) | **0** | 11 | 1 / 2 |
| plane candidates (8) | **0** | 7 | 1 / 0 |
| plane control hits (3) | 0 | 2 | 0 / 1 |

The control never passes. As a check of efficiency, 15 randomly chosen *known* T/Y dwarfs at the same faintness
(W2 > 14.8, μ < 1″/yr) were run through the same test (`neowise_known_validation.csv`): **12/15 pass**. The 3 that
fail have fitted motions consistent with CatWISE, but at < 3σ. So the test is ~80 % efficient, with 0/14 false passes. The 8 high-latitude survivors:

| CatWISE source | W2 | W1−W2 (CatWISE / AllWISE) | μ (″/yr) | d_phot (pc) | PS1 on track | note |
|---|---|---|---|---|---|---|
| J204928.79−443146.9 | 15.33 | 3.42 / > 3.3 | 0.71 | ~20 | — | **known**: WISEA J204928.59−443143.9, T7.3 (Tinney et al. 2018); see the correction above |
| J092328.77−195927.1 | 14.80 | 1.38 / 1.39 | 0.24 | 31 | z 20.9, y 19.3 | z−y ≈ 1.6; Legacy Surveys: z-only point source (z_AB 20.1, no g/r): **T-dwarf dropout** |
| J143327.65+092806.9 | 14.84 | 1.11 / 1.14 | 0.22 | 37 | z 21.0, y 19.4 | z−y ≈ 1.6; Legacy Surveys: z-only point source (z_AB 20.1, no g/r): **T-dwarf dropout** |
| J201201.07−062036.6 | 15.23 | 1.37 / 1.66 | 0.29 | 38 | y 20.1 only | |
| J193713.96−551440.0 | 15.03 | 1.14 / 1.13 | 0.22 | 39 | south of PS1 | |
| J104731.52+820036.8 | 15.44 | 1.26 / 1.12 | 0.23 | 44 | z 21.0 | Legacy Surveys: z-only point source (z_AB 20.6, no g/r): **T-dwarf dropout** |
| J171615.68+340159.2 | 15.54 | 1.09 / 1.09 | 0.27 | 51 | z 21.6, y 19.6 | Legacy Surveys: z-only (z_AB 20.5), but fitted as extended |
| J234430.82−173143.8 | 14.81 | 1.20 / 1.27 | 0.20 | 34 | grizy all detected | **doubtful**: a Gaia star (G = 19.6, ϖ = 0.6 mas, μ = 9 mas/yr) sits 1″ away; probably a blend |

So the NEOWISE test leaves **six plausible T dwarfs at 30–50 pc**; one of them (J1937−5514) later turned out to be in the 2026 Backyard Worlds list, so five remain (see the vetting below) (three of them optical dropouts in Legacy Surveys DR9 at exactly the WISE position),
each confirmed at three independent epochs (AllWISE 2010, CatWISE 2015.9, NEOWISE 2014–2024) and absent from
SIMBAD, 27 discovery tables and the UltracoolSheet. **The 8 plane candidates are not confirmed by NEOWISE.** The fast ones (J2046+3013,
J0455+5140) resolve to stationary sources, so the plane list should be treated as probable blends. In crowded fields
the 6″ WISE PSF makes single-exposure astrometry unreliable, so this is "unconfirmed", not "refuted".

**Vetting the T-dwarf candidates (2026-12-17; `results/highlat/followup/`; code: `src/followup.py`, `src/blink.py`).** Five of the six survive.

- **Recent discovery lists.**
  - The UltracoolSheet v2.0 lists none of the six.
  - The Backyard Worlds 2026 table (Schneider et al. 2026, AJ 171, 341; 3,086 L/T discoveries, read from its
    machine-readable table) contains **J1937−5514** (T4, 35 pc), so that one is not new. It also contains one other of
    our movers (`byw2026_match.csv`).
  - The SPHEREx T/Y tables of Cepeda-Arroita & Rebolo (2026, arXiv:2611.37777; 978 designations) contain none of the
    five. They do contain 26 of our other high-latitude movers that SIMBAD lacks, which independently supports those
    movers as real T dwarfs. That search requires W1−W2 ≥ 1.5, and the five fall below it.
- **Near-infrared.**
  - VHS detects J0923−1959, J2012−0620 and J1937−5514 within 0.5″ of their motion-propagated positions
    (`six_vhs.csv`). The known T7 J2049−4431 was run as a check and gives J−W2 = 3.0.
  - UKIDSS LAS DR11 detects **J1433+0928 in 2008.3, 0.1″ from its propagated position**. Its UKIDSS proper motion,
    (−204, +29) mas/yr, is independent of WISE and agrees. Its colours (Y−J = 1.22, J−H = 0.22, J−K = 0.23) are those
    of an early/mid T dwarf (`six_ukidss.csv`).
  - J1047+8200 has no near-infrared survey coverage that we could reach; J1716+3401 is in UHS (below).
- **Optical (Legacy Surveys DR10).** J0923−1959 has i−z = 3.5 and J1433+0928 has i−z ≈ 3.8, both T-dwarf dropouts.
  J2012−0620 has no DR10 counterpart.
- **Photometric types and distances:** T3–T5 at 27–53 pc. **J0923−1959 (≈T5, ≈27 pc) and J1433+0928 (≈T3.5,
  ≈38 pc) are the strongest.** J2012−0620 (extended in VHS, J−Ks = 0.70) and J1716+3401 (extended in Legacy Surveys)
  are the weakest.
- **Wide companions:** Gaia DR3 out to 1° finds nothing within 10⁴ au (`six_wide_companions.csv`).
- **SIMPLE archive** (3,632 sources, April 2026; full SQLite database queried locally): it recovers both known T dwarfs
  used as controls (J2049−4431 at 3″, WISEPC J092906.77+040957.9 at 11″) and none of the five (`simple_check.csv`).
- **Literature:** a web search finds nothing for any of the five.
- **Pre-submission checks (2026-12-17):**
  - **WISE blinks** ([`src/blink.py`](src/blink.py), [`docs/blinks/`](docs/blinks/)): W2 single-exposure frames are
    median-stacked at each of 22 visits, 2010–2024. All five are single sources moving along their CatWISE tracks.
    *Correction (same day):* the first version measured each visit's centroid in a box centred on the CatWISE-predicted
    position without sky subtraction, which pulls the measured track towards the prediction, so its "agrees within 2σ"
    was partly circular. The centroid now subtracts the sky, starts every visit from the same fixed pixel and recentres
    on the light, never using the prediction. With it, all five agree with CatWISE within 2.2σ in every component
    (`blink_centroids_motion.csv`; J1433's earlier μδ outlier is gone), but the motions come out 10–40 % low. The known
    T7 J2049 does the same (μδ −423 ± 53 vs −593), so the new centroid is biased towards zero motion, i.e. conservative.
  - **SPHEREx low-resolution spectra** ([`src/spherex_sed.py`](src/spherex_sed.py),
    [`docs/spherex_spectra.png`](docs/spherex_spectra.png), `spherex/indices.csv`): forced PSF photometry at the
    motion-propagated position in every SPHEREx DR1 exposure that covers each object (215–319 good exposures each;
    cutouts streamed from IRSA, nothing stored). **All five show the methane absorption that defines T dwarfs.** The
    flux at 3.20–3.55 µm is 0.09–0.29 of that at 3.90–4.20 µm (J0923 0.086 ± 0.015, J2012 0.12, J1716 0.14, J1047
    0.19, J1433 0.29). For comparison: the known T2–T4 J1937 gives 0.14, the T7.3 J2049 ≈ 0, and the L3.5 2MASS
    J0036+1821 0.97 (no methane). The H-band methane index (F 1.62–1.75 / F 1.52–1.60 µm) is 0.64–0.68 where measurable
    (L3.5: 1.17; T7.3: 0.15). The flux scale checks out: J0923's 243 µJy at 1.2–1.32 µm matches VHS J = 17.05, and
    J0036's 16,500 µJy matches J = 12.47. A neighbour can only add flux, not create a methane trough.
  - **UHS** (`followup.py uhs` → `uhs.csv`; WFAU WSA, UHS DR3): J1716+3401 is detected at J = 17.02 ± 0.02 (2013.7)
    and K = 16.95 ± 0.06 (2022.4), 0.26″ and 0.16″ from its predicted positions, point-like both times: two more
    independent epochs. Caveat: its J−W2 = 1.48 is bluer than the other four (1.9–2.6) and than J1937 (2.07). That is
    plausible for an early T, but it makes J1716 the weakest of the five on colour. UHS does not cover J1433 (it skips
    the UKIDSS LAS area).
  - **Gaia DR4** (ESA archive, `gaiadr4.gaia_source`, 10″ cones at epoch 2017.5): nothing within 7″ of any of the five
    or the controls, as in DR3.
  - **Two Zenodo releases from this week** were checked by position and contain none of the five or the controls:
    Pyo (2026-12-17), a catalogue-free SPHEREx ultracool-dwarf search (zenodo.25322803; final, lower-confidence,
    Gaia DR4 and Gagné-2026-matched tables), and Essai (2026-12-15), six Euclid DR1 + CatWISE candidates
    (zenodo.25244354).
  - **Image cutouts** ([`docs/cutouts/`](docs/cutouts/)): J0923, J1433, J1047 and J1716 are compact, very red point
    sources at the predicted position in Legacy Surveys DR10. J1716's "extended" catalogue fit looks spurious.
    J2012's missing DR10 counterpart is only a lack of z coverage: Pan-STARRS1 shows a classic dropout (absent in i,
    faint in z, detected in y). A G = 20.6 star 7″ away probably explains its extended VHS profile and red J−Ks.
  - **Gaia and parallax** (`gaia_parallax_check.csv`): no Gaia DR3 source within 7″ of any candidate, as expected for
    T dwarfs. CatWISE parallaxes (σ ≈ 60–90 mas) are consistent with, but do not constrain, the expected 19–37 mas.
  - **Recent literature** (`arxiv_2026_sweep.csv`): I parsed coordinates from the arXiv source files of 13
    brown-dwarf papers posted April–December 2026: Backyard Worlds ×3, SPHEREx ×2, Euclid DR1 ×4, LSST/Rubin ×2,
    SMDET-1 and a JWST pair. None contains any of the five. The positive controls are recovered (J1937 in Backyard
    Worlds 2026; J2049 and J1937 in the SPHEREx library). A 14th paper (CatWISE-2MASS-Gaia) requires a Gaia parallax
    and so cannot contain them.
- **All-VizieR cone search:** J0923−1959 returns only generic surveys. For the other four it could not be completed: the CfA mirror timed out
  for more than an hour. This check is
  **weak**: the known T7 J2049−4431, run as a control, also returns no brown-dwarf catalogue, because its discovery
  table is not in VizieR at that position. Novelty rests on the UltracoolSheet and the 2026 discovery tables above.

A draft Research Note on the five is in [`docs/discovery_note_draft.md`](docs/discovery_note_draft.md), with its figure; the RNAAS-format AASTeX v7 version (first person, one figure, no table, 1,495 words by the AAS texcount recipe, with AI-disclosure, funding and data acknowledgments; updated 2026-12-17 evening with the SPHEREx methane result, J1716's UHS photometry and the corrected blink centroids) is [`paper/cold_neighbours_rnaas.tex`](paper/cold_neighbours_rnaas.tex) (compiled: [`paper/cold_neighbours_rnaas.pdf`](paper/cold_neighbours_rnaas.pdf)). It is not
submitted. SPHEREx shows methane in all five, which makes them T dwarfs in all but name; a near-infrared spectrum
would fix each subtype.

**Companion scan (`results/highlat/cpm_scan_highlat.csv`).** 24 forward pairs and **0** time-reversed pairs. Every
forward pair is a known benchmark: Ross 458C, GJ 570D, Wolf 940B, Wolf 1130B, G 204-39B, LP 738-14B, HD 126053B,
BD+06 2986B, G 48-43B, L 122-88B and others. The rest are self-matches or artefacts around 40 Eri and Groombridge
1830. **12 known brown-dwarf companions were recovered blind; no new pair.**

**Novelty-method fixes made for this run.** SIMBAD stores fast movers at their discovery epoch. The upload now
samples the whole track back to 1998, and any SIMBAD UCD within 30″ + 20·μ is accepted. This caught the Y0pec
WISE J1639−6847 and a T7.5 whose CatWISE motion has the wrong sign. One known caveat: J084453.31+552005.9 (μ =
5.6″/yr) is probably a chance two-epoch match; its blink shows no motion (below).

## Method

1. **Stream** ([`src/fetch.py`](src/fetch.py)). Query CatWISE2020 at IRSA by ADQL, one HEALPix nside-8 polygon per
   query, with loose cuts applied on the server. One small CSV per tile, resumable.
2. **Quality cuts** ([`src/candidates.py`](src/candidates.py)):
   - |b| < 10°.
   - unWISE artefact flags `00`.
   - No upper-case (spurious) AllWISE contamination flag.
   - nb ≤ 3.
   - Motion S/N ≥ 6 and W2 S/N ≥ 10.
   - 8 < W2 < 15.6 (bright enough for AllWISE to see it earlier).
3. **Earlier-epoch test, with its time-reversed control.** Move each source by its own motion to the AllWISE epoch
   (Δt = 4.85 yr). Search AllWISE there, and at the time-reversed position, by table upload. A hit counts only if
   all of the following hold:
   - It has similar W2 (±0.75 mag) and a positional offset within 3σ of the motion error.
   - It is clean (no spurious flag), red (W1−W2 > 0.8) and not dusty (not W3 S/N > 5 with W2−W3 > 3).
   - It is measurably closer to the moved position than to the CatWISE position, i.e. the motion is resolved.
   - No *different* AllWISE source of similar brightness sits at the CatWISE position, and no stationary CatWISE
     source sits at the AllWISE position.
   - **Swarm veto:** no more than 5 other quality movers (> 0.5″/yr) within 15′. This removes moving nebulosity,
     such as the Cas A light echoes and Cygnus X.

   All rules are applied identically to the forward and the reversed position.
4. **Novelty** ([`src/novelty.py`](src/novelty.py), [`src/bd_lists.py`](src/bd_lists.py), [`src/ucs_check.py`](src/ucs_check.py)): SIMBAD by table upload, then 27 VizieR discovery tables, then the UltracoolSheet.
5. **Extra epochs** ([`src/ps1_track.py`](src/ps1_track.py), [`src/track_check.py`](src/track_check.py)):
   Pan-STARRS1, 2MASS and Gaia DR3, each on the forward track and on the time-reversed track.
6. **Blind recovery** ([`src/known.py`](src/known.py), [`src/analyze.py`](src/analyze.py)): 1,386 SIMBAD L5–Y
   dwarfs were cross-matched to CatWISE. They are also used to calibrate M_W2(W1−W2), and nothing else.

## Lessons (useful to anyone doing this)

- **In the plane, apparent fast red movers are almost all artefacts.** Of 71k quality sources, only 30 survive an
  independent earlier epoch. The time-reversed position is a cheap, honest control for that test: run it with
  identical rules.
- **Slow movers need care.** At under 0.5″/yr, the source's own earlier detection sits within a few arcsec of its
  current position. A naive "is there already something here" veto then throws out real dwarfs. Fixing this raised
  blind recovery from 5/16 to 12/16.
- **Colour consistency between epochs** kills diffraction spikes. **W2−W3** kills dusty wanderers. **Mover
  clustering** kills light echoes.
- **Check the UltracoolSheet *and* the newest discovery papers' own tables before calling anything new.** SIMBAD and VizieR both missed a published T7 (Tinney et al. 2018), and a 2026 Backyard Worlds table not yet in VizieR contained a sixth candidate.
- **SIMBAD stores recent discoveries at later epochs.** Search at both the current and the back-propagated
  position.
- **The selected population misses known T dwarfs that are blended, saturated, or moving < 0.3″/yr** (21 of 44 in
  the area fail the quality cuts). Completeness is quoted for the targeted population only.

## Reproduce

Everything below uses public services (IRSA, ESO, NOIRLab Astro Data Lab, MAST, the CfA VizieR mirror, SIMBAD,
Legacy Surveys, arXiv, SIMPLE). Tools: Python 3.11; LaTeX (pdflatex, bibtex) only to rebuild the note.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

**1. Stream CatWISE**, storing only the rows that pass the loose cuts. The 184 plane tiles (59 MB) are committed in
`data/tiles/`; the high-latitude tiles are not, and `--all` fetches them (already-fetched tiles are skipped).
```bash
.venv/bin/python src/fetch.py --all              # whole sky; --maxb 10 for the plane only (~2 h)
```

**2. Known dwarfs** for blind recovery: `data/simbad_ucd.csv` comes from the SIMBAD query below (`src/tap.py` runs it
with retries), then
```bash
.venv/bin/python src/known.py
```
`SELECT main_id,ra,dec,pmra,pmdec,plx_value,sp_type,otype FROM basic WHERE (sp_type LIKE 'T%' OR sp_type LIKE 'Y%' OR sp_type LIKE 'L%' OR otype='BD*' OR otype='BD?') AND ra IS NOT NULL`

**3. Two-epoch search, novelty and checks.** Plane: the defaults. High latitude: set the environment first.
```bash
export CNS_MINB=10 CNS_MAXB=91 CNS_RES=results/highlat   # omit for the plane (results/)
.venv/bin/python src/candidates.py && .venv/bin/python src/novelty.py
.venv/bin/python src/analyze.py && .venv/bin/python src/ps1_track.py && .venv/bin/python src/track_check.py
.venv/bin/python src/bd_lists.py                  # 27 VizieR brown-dwarf / high-PM tables
.venv/bin/python src/ucs_check.py                 # needs the UltracoolSheet, see below
.venv/bin/python src/neowise_track.py             # third epoch (NEOWISE-R single exposures)
.venv/bin/python src/neowise_track.py --validate  # same test on 15 known faint T/Y dwarfs
.venv/bin/python src/cpm_scan.py $CNS_RES/candidates_all.csv highlat   # Gaia co-moving companions (tag: plane/highlat)
```
The UltracoolSheet (Best et al., v2.0) is not redistributed here: download
`UltracoolSheet - Main - In Progress.csv` from [Zenodo record 15802304](https://doi.org/10.5281/zenodo.15802304) and
save it as `data/ucs/main_in_progress.csv` (`ucs_check.py` and `note_figure.py` read it).

**4. Vetting the five candidates** (`results/highlat/followup/`, `docs/blinks/`, `docs/cutouts/`):
```bash
.venv/bin/python src/followup.py all              # VHS, UKIDSS, LS DR10, Gaia, companions, SIMPLE, UHS, arXiv 2026, cutouts
.venv/bin/python src/blink.py J092328.77-195927.1 J143327.65+092806.9 J104731.52+820036.8 \
                              J201201.07-062036.6 J171615.68+340159.2 J204928.79-443146.9 J193713.96-551440.0
.venv/bin/python src/blink.py --fit results/highlat/followup/blink_centroids.csv     # motions vs CatWISE
# SPHEREx spectra (~20 min per object): NAME RA DEC PMRA PMDEC [EPOCH], pm in arcsec/yr; see logs for the values used
.venv/bin/python src/spherex_sed.py J0923 140.8698892 -19.9909021 -0.17354 0.17000
.venv/bin/python src/spherex_sed.py L3.5ctrl_2M0036 9.0712578 18.3534073 0.99909 0.13700
.venv/bin/python src/spherex_sed.py index J0923 ... ; .venv/bin/python src/spherex_sed.py plot J0923 ...
.venv/bin/python src/note_figure.py               # five_candidates.csv and the note's figure
```
Steps can be run one at a time (`src/followup.py vhs`, `... arxiv`, etc.). Live services change: SIMPLE, arXiv and
the survey archives are re-queried each time, so counts can grow.

**5. The Research Note** (`paper/`): `pdflatex`, `bibtex`, `pdflatex` ×2 on `cold_neighbours_rnaas.tex`. The author
email is read from a local `paper/email.tex`, which is not in the repository.

## Next steps

Things that can be done now, from public data:
- **Done 2026-12-17:** the 23 high-latitude movers that failed the NEOWISE test were blinked
  (`docs/blinks_neowise_fail/`, `blink_centroids_neowise_fail_motion.csv`). None moves significantly and almost all
  disagree with CatWISE, so the NEOWISE rejections stand and no new movers come out. J1716's UHS photometry and
  SPHEREx spectra of all five are also done (above).
- **unTimely** was dropped: it is built from the same WISE/NEOWISE frames as the blinks, so it would not be an
  independent epoch, and it is only served as per-tile files.
- **SPHEREx spectra for the other movers:** run `src/spherex_sed.py` on the 26 SIMBAD-unknown movers that the SPHEREx
  T/Y tables contain, and on the NEOWISE-unconfirmed ones; methane is a motion-independent test.
- **A wider net** (W1−W2 > 0.7, motion > 0.1″/yr): in progress in a separate run (`results/wide`).
- **The Galactic plane:** VVV/VIRAC2 (|b| < 2° in the bulge and southern disc) and UKIDSS GPS for 2–3 more epochs
  and colours.

Needs telescope time or people:
- Near-infrared spectra of the five for subtypes, J0923−1959 first (J ≈ 17; about an hour of IRTF/SpeX prism or a
  short ESO/X-shooter slot).
- A word with the Backyard Worlds team, to check that none of the five is in an unpublished list.
- After publication, ask the UltracoolSheet and SIMPLE maintainers to add the five.

## Data and credits

CatWISE2020 (Marocco et al. 2021), AllWISE (Cutri et al. 2013), NEOWISE-R (Mainzer et al. 2014), unWISE (Schlafly
et al. 2019) and 2MASS (Skrutskie et al. 2006) via NASA/IPAC IRSA. Gaia DR3 via IRSA; Gaia DR4 via the ESA archive. SPHEREx DR1 spectral images (doi:10.26131/IRSA678) via IRSA.
UKIRT Hemisphere Survey DR3 (Dye et al. 2018) via the WFAU WSA. Pan-STARRS1 DR2 via MAST.
SIMBAD (CDS, Strasbourg; CfA mirror). See [`docs/LITERATURE.md`](docs/LITERATURE.md).

Code: MIT. Results tables: CC BY 4.0. Author: Craig Walton (ORCID 0000-0003-2659-644X). Built with Claude Code.
