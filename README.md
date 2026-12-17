# Cold neighbours hiding in the Galactic plane: a CatWISE search for nearby brown dwarfs, with time-reversed controls

A streamed search of **CatWISE2020** motions for nearby, cold brown dwarfs (T and Y dwarfs within ~50 pc) in the
crowded Galactic plane (|b| < 10°). That is where the solar neighbourhood census is least complete. Every
apparent fast, red mover is tested against an **independent earlier epoch** (AllWISE, 2010). The identical test is
applied at the **time-reversed** position as a false-alarm control. Known dwarfs are used only afterwards, to
measure blind recovery. Null and negative results are reported as results.

![summary](results/summary.png)

**Status as of 2026-12-16 (one night, first full pass of the plane).** Machine-readable totals are in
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

## Candidates (two-epoch confirmed, not in SIMBAD)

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

**Literature cross-check across all of VizieR (`src/vizier_any.py`, `results/vizier_any.csv`).** For each candidate,
every VizieR catalogue with a source within 5″ was listed, at both the CatWISE and the J2000 position.
- **No brown-dwarf, Backyard Worlds or ultracool catalogue lists any of the 6 candidates where the query worked.**
  For the other 4 (J0455+5140, J0646+0055, J0334+5835, J0152+5509) the all-catalogue query timed out twice.
- The 110–152 catalogues per position are generic surveys plus K/M-dwarf and high-proper-motion lists. They come
  from unrelated field stars within 5″, which is normal in the plane.
- Checking Gaia DR3 directly (`r` ≤ 14″) supports this. No candidate has a Gaia source within 2″ moving like it, and
  no nearby (ϖ > 5 mas) Gaia star sits within 13″ of any of them.
- **One loose end:** VizieR lists the Gaia Catalogue of Nearby Stars and Kervella et al. 2022 within 5″ of
  J073659.44−194732.5. Nothing in Gaia DR3 at that position explains this, so it should be checked by hand.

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
4. **Novelty** ([`src/novelty.py`](src/novelty.py)): SIMBAD by table upload.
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
- **SIMBAD stores recent discoveries at later epochs.** Search at both the current and the back-propagated
  position.
- **The selected population misses known T dwarfs that are blended, saturated, or moving < 0.3″/yr** (21 of 44 in
  the area fail the quality cuts). Completeness is quoted for the targeted population only.

## Reproduce

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/fetch.py --maxb 10        # ~2 h, ~60 MB
.venv/bin/python src/known.py                  # needs data/simbad_ucd.csv (SIMBAD query in docs)
.venv/bin/python src/candidates.py && .venv/bin/python src/novelty.py
.venv/bin/python src/analyze.py && .venv/bin/python src/ps1_track.py && .venv/bin/python src/track_check.py
```

The SIMBAD query that makes `data/simbad_ucd.csv`, run on the `basic` table:
`SELECT main_id,ra,dec,pmra,pmdec,plx_value,sp_type,otype FROM basic WHERE (sp_type LIKE 'T%' OR sp_type LIKE 'Y%' OR sp_type LIKE 'L%' OR otype='BD*' OR otype='BD?') AND ra IS NOT NULL`.
`src/tap.py` runs it with retries.

## Next steps

- Check the candidates against the Backyard Worlds discovery lists and the UltracoolSheet.
- Image the candidates at the unWISE time-resolved epochs (WiseView-style blinks).
- Extend to |b| > 10° as a control on method performance where the census is nearly complete.
- Use VVV/VIRAC2 (|b| < 2° in the bulge and southern disc) and UKIDSS GPS for 2–3 more epochs and colours.

## Data and credits

CatWISE2020 (Marocco et al. 2021), AllWISE (Cutri et al. 2013), NEOWISE-R (Mainzer et al. 2014), unWISE (Schlafly
et al. 2019) and 2MASS (Skrutskie et al. 2006) via NASA/IPAC IRSA. Gaia DR3 via IRSA. Pan-STARRS1 DR2 via MAST.
SIMBAD (CDS, Strasbourg; CfA mirror). See [`docs/LITERATURE.md`](docs/LITERATURE.md).

Code: MIT. Results tables: CC BY 4.0. Author: Craig Walton (ORCID 0000-0003-2659-644X). Built with Claude Code.
