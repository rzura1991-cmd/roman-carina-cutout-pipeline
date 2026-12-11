# Nancy Grace Roman Space Telescope: Complete Pipeline, Astrophysics & Workflow Master Book

**Compiled Edition:** December 2026 | **Target Field:** Carina Nebula / Gum 31 (`Pixel #586797`, `RA = 158.7438°`, `Dec = -58.6254°`)

---

## Table of Contents
1. **Chapter 1:** Roman Data Levels (L0–L5), Cloud Access & WCS Fundamentals
2. **Chapter 2:** Multi-Telescope Synergy, Coronagraphy, HWO & IMAP
3. **Chapter 3:** Building, Troubleshooting & Refining `roman_pixel_pipeline2.py`
4. **Chapter 4:** Scientific Results — Carina Nebula / Gum 31 (`Pixel #586797`)
5. **Chapter 5:** Open-Science Publishing, GitHub Setup & Privacy Hygiene
6. **Chapter 6:** Command-Line (CLI), PowerShell & LaTeX Scientific Workflows
7. **Chapter 7:** Notebook Session Extraction, Archiving & Formatting Workflows

---

# Chapter 1: Roman Data Levels (L0–L5), Cloud Access & WCS Fundamentals

## 1.1 Overview: MAST vs. Roman Research Nexus
* **MAST (Mikulski Archive for Space Telescopes):** The permanent repository storing Roman images and catalogs on AWS cloud servers (`s3://stpubdata/...`). Local Python scripts connect directly to MAST via `astroquery.mast` to stream or download targeted cutouts.
* **Roman Research Nexus (RRN):** A browser-based JupyterLab cloud computing platform hosted by STScI in the same AWS region (`us-east-1`) as MAST, pre-configured with `roman_datamodels`, `astropy`, and `photutils` for analyzing multi-terabyte datasets without local downloads.

## 1.2 Roman WFI Data Levels (L0 through L5)
| Level | Name & Suffix | Function | How It Operates |
| :--- | :--- | :--- | :--- |
| **L0** | Raw Telemetry *(Not public)* | Preserves exact binary radio packets from the spacecraft. | Ground antennas capture and archive raw packetized telemetry internally. |
| **L1** | Uncalibrated Ramps (`_uncal.asdf`) | Converts radio packets into 3D detector ramp cubes. | Unpacks telemetry across all 18 WFI detectors prior to artifact removal. |
| **L2** | Calibrated Exposures (`_cal.asdf`) | Removes instrument artifacts and calibrates physical brightness. | `romancal` fits ramp slopes, subtracts dark current, applies flat-fields, removes cosmic rays, and calibrates pixels to `MJy/sr`. |
| **L3** | Co-Added Mosaics (`_coadd.asdf`, `_i2d.asdf`) | Stitches multiple exposures and fields of view into a deep sky mosaic. | Corrects geometric distortion, aligns exposures onto a shared sky grid (WCS), and averages overlapping frames. |
| **L4** | Extracted Catalogs & Maps (`.parquet`, `_segm.asdf`) | Converts pixel images into source tables and segmentation maps. | Automated detection software measures positions, fluxes, morphologies, and 1D spectra. |
| **L5** | Community Products *(Custom formats)* | Shares specialized science products contributed by researchers. | High-level custom stacks, light curves, or specialized catalogs uploaded back to MAST. |

### Identifying L3 Data in NASA Outreach Releases
* Although public outreach pages (such as *Adopt a Pixel* for the Carina Nebula Complex, measuring `45,680 × 28,406` pixels across three fields of view and seven filters) do not explicitly use the label "Level 3," stitching multiple overlapping fields of view into a continuous mosaic defines it as an **L3 co-added product** (`_coadd.asdf`).
* In the MAST Portal, filter by **Mission = ROMAN**, **Calibration Level = 3**, and product suffix **`_coadd.asdf`**.

## 1.3 Inside a Roman `.asdf` File & Coordinate Offsets
* **ASDF Tree Structure:** Opening an L3 file with `dm = roman_datamodels.open("filename_coadd.asdf")` exposes `dm.data` (2D science array in `MJy/sr`), `dm.err` (uncertainty array), `dm.dq` (bitmask data quality flags), `dm.weight` / `dm.var_poisson` / `dm.var_rnoise`, and `dm.meta` (observation metadata and `dm.meta.wcs`).
* **Pixel-to-Sky Offset Calculation (`Pixel #586797`):**
  * Carina Mosaic Center: `(22840, 14203)` at `RA₀ = 159.2458°`, `Dec₀ = -58.6167°`.
  * Target Pixel `(31396, 13917)` offset: `Δx = +8556 px`, `Δy = -286 px` (`+941.16"`, `-31.46"` at `0.11"/px`).
  * Accounting for spherical sky convergence (`cos(-58.6167°)`), the North-up estimated sky coordinate is **`RA = 158.7438°`, `Dec = -58.6254°`** (`10h 34m 58.5s, -58° 37' 31.5"`).

```python
import numpy as np
import astropy.units as u
from astropy.coordinates import SkyCoord
from astropy.nddata import Cutout2D
from astropy.wcs import WCS
import roman_datamodels as rdm

asdf_file = "roman_carina_f158_coadd.asdf"
x_px, y_px = 31396, 13917

with rdm.open(asdf_file) as dm:
    ra_deg, dec_deg = dm.meta.wcs(x_px, y_px)
    sky_pos = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg, frame="icrs")
    print(f"Pixel ({x_px}, {y_px}) -> RA: {ra_deg:.6f} deg, Dec: {dec_deg:.6f} deg")
    data = np.nan_to_num(dm.data, nan=0.0)
    wcs_fits = WCS(dm.meta.wcs.to_fits())
    cutout = Cutout2D(data, position=(x_px, y_px), size=(200, 200), wcs=wcs_fits)
```

### Q&A Reference Log (Chapter 1)
* **Q:** *Is the cloud-based Roman Research Nexus the same archive as MAST?*
  * **A:** They are complementary parts of one system: MAST stores the permanent files on AWS S3, while the Roman Research Nexus is a cloud JupyterLab environment hosted in `us-east-1` right next to MAST storage so researchers can run Python notebooks without downloading terabytes locally.
* **Q:** *What are Roman data levels L0–L5, and did NASA's Adopt a Pixel webpage state that Pixel #586797 comes from L3?*
  * **A:** L0 is raw telemetry, L1 is uncalibrated 3D ramps (`_uncal.asdf`), L2 is calibrated individual exposures (`_cal.asdf`), L3 is stitched co-added mosaics (`_coadd.asdf`), L4 is extracted catalogs/segmentation maps, and L5 is community-contributed products. NASA's public webpage describes the Carina image as stitched from three fields of view (`45,680 × 28,406` px), which technically defines an L3 mosaic even though the outreach text avoids the "L3" jargon.
* **Q:** *How do I filter for L3 files in MAST, calculate the sky offset for pixel `(31396, 13917)`, and inspect `.asdf` structure?*
  * **A:** Filter MAST by `Mission=ROMAN`, `Calibration Level=3`, and suffix `_coadd.asdf`. Pixel `(31396, 13917)` sits `(+8556, -286)` pixels from mosaic center, corresponding to `RA ≈ 158.7438°, Dec ≈ -58.6254°`. Inside `.asdf`, `roman_datamodels.open()` exposes `dm.data`, `dm.err`, `dm.dq`, `dm.weight`, and `dm.meta.wcs`.

---

# Chapter 2: Multi-Telescope Synergy, Coronagraphy, HWO & IMAP

## 2.1 Multi-Wavelength Astronomy & Observatory Comparison
Modern astrophysicists routinely combine observations across multiple observatories to capture different physical regimes across the electromagnetic spectrum:

| Specification | James Webb Space Telescope (JWST) | Nancy Grace Roman Space Telescope | Habitable Worlds Observatory (HWO) *(Planned)* |
| :--- | :--- | :--- | :--- |
| **Launch / Status** | Dec 2021 (Active) | Aug 30, 2026 (Active) | Targeted 2040s (Concept maturation) |
| **Primary Mirror** | `6.5 m` (18 hexagonal segments) | `2.4 m` (Single monolithic mirror) | `~6.0 – 8.0 m` (Segmented ultra-stable) |
| **Wavelength Range** | `0.6 – 28.5 µm` (Red visible to mid-IR) | `0.48 – 2.30 µm` (Visible to near-IR) | `~0.1 – 2.5 µm` (UV, visible, near-IR) |
| **Field of View** | Narrow (`~2.2' × 2.2'` per NIRCam module) | Ultra-wide (`~0.28 sq. deg`; 100× Hubble/Webb) | Narrow (`~3' × 2'` high-res + coronagraph) |
| **Operating Temp** | Cryogenic (`~40–45 K`) | Near room temperature (`~265 K` mirror) | Room temperature with picometer stability |
| **Coronagraph Contrast** | `~10⁻⁵` to `10⁻⁶` (Static masks) | `~10⁻⁸` to `10⁻⁹` (Active deformable mirrors) | `~10⁻¹⁰` (10-billion-to-1 for Earth-like worlds) |
| **Core Mission** | First galaxies, deep mid-IR spectra, transits | Dark energy, microlensing census, wide surveys | Direct imaging & biosignatures on 25+ Earth analogs |

### Three-Observatory Joint Science Workflows
1. **Planetary System Profiling:** Roman maps wide outer debris belts and gas giants; Webb measures thermal mid-IR glow (`CO₂`, `CO`) from warm dust; HWO probes the inner habitable zone in UV/visible reflected light for `O₂`, `O₃`, `H₂O`, and ocean glint.
2. **Star-Forming Nebula Tomography:** Roman sweeps the macro cloud complex, Hubble/HWO resolves hot ionized gas pillars in UV/optical, and Webb penetrates dense dark dust cores in mid-IR.
3. **Time-Domain Hand-Offs:** Roman's wide field discovers transient supernovae or microlensing events and hands coordinates to Webb and HWO for rapid spectroscopic follow-up.

## 2.2 Roman Coronagraph Instrument & Atmospheric Spectroscopy
* **Active Wavefront Control:** Uses two 2-inch flexible mirrors backed by >3,200 micro-actuators moving by ~10 picometers to flatten rippled starlight waves in real time.
* **Destructive Interference & Dark Hole Digging:** Hybrid Lyot and Shaped Pupil masks cancel >99.9999% of host starlight while ground-in-the-loop algorithms at JPL iteratively suppress residual speckles. Because an orbiting planet's light arrives at a slight angular tilt, it bypasses cancellation and hits an EMCCD photon-counting camera cooled to `-90 °C`.
* **Amici Prism Spectroscopy:** Isolates the planet's dot through a tiny slit and spreads light (`675–785 nm`, `R ≈ 50`) to detect molecular absorption barcodes such as methane (`CH₄` around `729 nm`) and water vapor (`H₂O`).
* **Technology Demonstrator Scope:** Allocated ~90 days (~2,200 hours) in the first 18 months to observe benchmark targets (*47 Ursae Majoris*, *Epsilon Eridani*, *Beta Pictoris*, *Tau Ceti*, *Epsilon Indi A*) alongside 40 vetted CorGI-REx reference stars (`V < 3 mag`, `< 2 mas`, strictly single).

## 2.3 Milky Way Core & Related Institutions / Missions
* **Sagittarius A\*:** Located in the fiery-orange central knot just below the dark dust lane of Roman's Galactic Center mosaic at `RA 17:45:40.04, Dec -29:00:28.10` (`266.4168°, -29.0078°`), ~26,000 light-years away.
* **IAP vs. IMAP:**
  * **IAP (Institut d'Astrophysique de Paris):** Major French astrophysics institute leading data processing for missions like *Euclid* (and *KIT's Institute for Astroparticle Physics* in Germany).
  * **IMAP (Interstellar Mapping and Acceleration Probe):** NASA heliophysics mission stationed at Sun–Earth L1 (launched Sept 2025, prime mission Feb 2026) carrying 10 particle, dust, and magnetic instruments (including ENA imagers `IMAP-Lo/Hi/Ultra`, `HIT`, `IDEX`, and `I-ALiRT`) to map the heliosphere's outer boundary rather than imaging photons like Roman or JWST.

## 2.4 Reprojecting Hubble, Roman & Webb onto One Pixel Grid
```python
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
import roman_datamodels as rdm
from reproject import reproject_interp

with rdm.open("roman_l3_f158.asdf") as roman_dm:
    roman_data = np.array(roman_dm.data, dtype=np.float32)
    roman_wcs = roman_dm.meta.wcs
    target_shape = roman_data.shape

with fits.open("hubble_f814w_drz.fits") as hst_hdul:
    hst_aligned, _ = reproject_interp(
        (hst_hdul["SCI"].data, WCS(hst_hdul["SCI"].header)),
        output_projection=roman_wcs,
        shape_out=target_shape,
    )
```

### Q&A Reference Log (Chapter 2)
* **Q:** *Where is the Milky Way's black hole in the Roman Galactic Center mosaic, and how does the Roman Coronagraph bend light and detect gases?*
  * **A:** Sagittarius A\* sits inside the bright golden-orange knot below the central dust band (`RA 17:45:40.04, Dec -29:00:28.10`). The coronagraph reshapes wavefronts using deformable mirrors (>3,200 actuators) and destructive-interference masks so off-axis planet light survives and passes through an Amici prism (`675–785 nm`) to reveal `CH₄` and `H₂O` absorption dips.
* **Q:** *Will the coronagraph survey thousands of exoplanets, and what are its top target stars?*
  * **A:** No—it is a ~90-day technology demonstrator focused on a handful of nearby giants and disks (*47 UMa*, *Epsilon Eridani*, *Beta Pictoris*, *Tau Ceti*, *Epsilon Indi A*) calibrated against 40 CorGI-REx reference stars, paving the way for NASA's 2040s *Habitable Worlds Observatory (HWO)* (`10⁻¹⁰` contrast).
* **Q:** *Do astrophysicists combine data from several telescopes, and what is IMAP?*
  * **A:** Yes, multi-wavelength astronomy combines wide surveys (Roman) with deep zoom/spectroscopy (Hubble, JWST, HWO) resampled onto a shared WCS via `reproject`. IMAP is NASA's L1 heliophysics probe mapping the heliosphere boundary via Energetic Neutral Atoms (ENAs) and interstellar dust.

---

# Chapter 3: Building, Troubleshooting & Refining `roman_pixel_pipeline2.py`

## 3.1 Python Environment Setup on Windows 11 (Without Conda)
* **Python Version:** Clean installation of **Python 3.12.7** (64-bit, with *"Add python.exe to PATH"* checked) using standard `venv` + `pip` avoids broken legacy Conda 3.9 paths after Windows 11 updates.
* **Antivirus / `s3fs` Optimization:** Installing `s3fs` unpacks >15,000 tiny `botocore` JSON files that can cause Windows Defender or McAfee real-time scanning to stall. Either exclude `roman-env/` from real-time scanning or install core packages without `s3fs` so the script uses MAST HTTPS downloads.

```powershell
py -3.12 -m venv roman-env
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
.\roman-env\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3.2 Key Engineering & Bug-Fix Milestones
1. **MAST Footprint Polygon Filtering (`point_in_s_region`):** Cone searches around Carina return hundreds of neighboring Level 3 tiles (e.g., `160m57x36y44` where `world_to_pixel_values()` returns `NaN`). Parsing `s_region` polygons and sorting by angular distance (`dist_deg`) isolates the exact sky cell **`160m57x30y41`** across `F106`, `F184`, and `F213`.
2. **Windows `MAX_PATH` & S3 Sync Workaround:** Calling `Observations.disable_cloud_dataset()` and downloading with `flat=True` into a short root path (`F:/rdl`) prevents `[Errno 2]` path-length errors and avoids unsynced S3 bucket keys on fresh releases.
3. **GWCS to FITS TAN-WCS Conversion:** Because Roman L3 `dm.meta.wcs` is a `gwcs.WCS` object without `.slice` or `.wcs.crpix`, constructing a clean 2D TAN-projected `astropy.wcs.WCS` at `(ra_deg, dec_deg)` with `cdelt = [-0.11/3600, 0.11/3600]` ensures seamless compatibility with `reproject_adaptive`, `photutils`, and FITS export.
4. **`photutils 3.x` API Compatibility:** Explicitly passing `columns=["label", "area", "x_centroid", "y_centroid", "fwhm", "ellipticity", "kron_radius", "orientation"]` to `SourceCatalog.to_table()` prevents `KeyError` issues on updated snake_case column names and supplies true PSF `fwhm` measurements.
5. **FITS ASCII Header Sanitization:** Encoding `TARGET` strings with `.encode("ascii", "replace").decode("ascii")` eliminates `ValueError` from Unicode em-dashes in FITS headers.
6. **DS9 Region Quote Escaping & Headless Matplotlib:** Using outer single quotes `'...'` around DS9 `ellipse(...)` / `circle(...)` strings containing arcsecond `"` marks prevents `SyntaxError`, and setting `matplotlib.use("Agg")` prevents Windows Tcl/Tk errors.
7. **Memory Optimization for 8 GB RAM + External HDD:** Running active scripts/environments on the internal `C:\` SSD and calling `del data; gc.collect()` inside `slice_local_roman_asdf()` immediately releases each ~250–500 MB `.asdf` mosaic array after slicing the `200 × 200` cutout.

## 3.3 Refined Source Detection & Morphological Classification
* **Detection Parameters:** Raising `detect_snr_threshold` to `2.6–3.2` and `detect_npixels` to `8–9` on the inverse-variance `F184 + F213` detection stack eliminates false wispy nebular ripples in Carina's ionized gas.
* **Diffraction-Spike Star vs. Galaxy Separation:** Bright foreground stars (`F213 < 20.5` AB mag, `ellipticity < 0.45`) exhibit 6-pointed Roman diffraction spikes that inflate `fwhm_px > 2.4`. Explicitly flagging `is_bright_star` preserves them as `point_star` (cyan), leaving genuine faint extended objects (`fwhm_px > 2.4`, `ellipticity < 0.65`, `F213 < 25.2`) as `candidate_galaxy` (green), and flagging `F106` dropouts or extreme reddened objects (`F106 - F213 ≥ 1.5` mag) as `embedded_protostar` (magenta).

```python
mag_213 = row.get("f213_ab_mag", np.nan)
is_bright_star = np.isfinite(mag_213) and (mag_213 < 20.5) and (row["ellipticity"] < 0.45)
is_coherent_galaxy = (
    (not is_bright_star)
    and (row["fwhm_px"] > 2.4)
    and (row["ellipticity"] < 0.65)
    and (np.isfinite(mag_213) and mag_213 < 25.2)
)
is_extended = is_coherent_galaxy
```

### Q&A Reference Log (Chapter 3)
* **Q:** *Is Conda required, is Python 3.12.7 compatible, and why did `pip install` freeze under McAfee?*
  * **A:** Conda is not required; Python 3.12.7 with `venv` and `pip` works natively. `pip` paused while McAfee real-time scanning inspected >15,000 `s3fs`/`botocore` JSON files; waiting for extraction to finish (or skipping `s3fs`) resolves it.
* **Q:** *How did we fix the NaN tile bounds, Windows path length errors, `gwcs` slicing, `photutils 3.x` columns, and diffraction-spike star misclassifications?*
  * **A:** Filtering MAST `s_region` polygons locked onto tile `160m57x30y41`; `Observations.disable_cloud_dataset()` with `flat=True` into `F:/rdl` fixed downloads; building a 2D TAN `WCS` solved `gwcs` slicing; `columns=[...]` with `x_centroid`/`y_centroid` fixed `photutils 3.x`; and an `F213 < 20.5` mag brightness rule prevented diffraction-spike stars from being labeled as galaxies.
* **Q:** *Is an 8 GB RAM PC with an external F:\ drive sufficient for targeted cutouts?*
  * **A:** Yes—keeping `roman-env` on the internal `C:\` SSD and adding `del data; gc.collect()` after slicing keeps peak RAM under 1 GB without hardware upgrades.

---

# Chapter 4: Scientific Results — Carina Nebula / Gum 31 (`Pixel #586797`)

## 4.1 Observation Summary
* **Target Region:** Carina Nebula Complex / Gum 31 (`NGC 3324`), Pixel `#586797` (`x = 31396, y = 13917`)
* **Cutout Center (J2000):** `RA = 158.7438°` (`10h 34m 58.51s`), `Dec = -58.6254°` (`-58° 37' 31.4"`)
* **Dimensions & Tile:** `200 × 200` pixels (`22.0" × 22.0"` at `0.11"/px`), matched across Roman WFI sky-cell `160m57x30y41` in `F106` (`1.06 µm`), `F184` (`1.84 µm`), and `F213` (`2.13 µm`).
* **Surface Brightness Calibration:** Fluxes in `MJy/sr` converted via pixel solid angle (`sr/px`) to AB magnitudes (`m_AB = -2.5 log10(F_Jy) + 8.90`), spanning `15.70` to `28.49` AB mag.

## 4.2 Brightest Detections & ESA Gaia DR3 Parallax Confirmation
Cross-matching the brightest Roman `point_star` detections against **ESA Gaia DR3** (`gaiadr3.gaia_source`) confirms three sibling stars at the ~8,600–9,000 light-year distance of Gum 31 (`Plx ≈ 0.362–0.378 mas`), alongside a luminous star (`ID #23`) completely obscured at optical wavelengths:

| Roman ID | RA (J2000) | Dec (J2000) | `F106` | `F213` | `F106 - F213` | Gaia DR3 Source ID | Gaia `G` | Parallax (`mas`) | Est. Distance (`ly`) | Interpretation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **#64** | `158.738701` | `-58.622509` | `15.70` | `15.70` | `-0.002` | `5351413325358879232` | `19.70` | `0.082` | `~39,870` | Distant background / halo star |
| **#55** | `158.741927` | `-58.624087` | `16.89` | `16.50` | `+0.39` | `5351413256639399552` | `19.81` | `0.362` | `~9,012` | **Gum 31 cluster member** |
| **#32** | `158.747078` | `-58.626569` | `17.37` | `17.17` | `+0.20` | `5351413256661625344` | `17.28` | `0.247` | `~13,180` | Background Galactic disk star |
| **#23** | `158.741112` | `-58.628320` | — | `17.42` | — | *No Gaia DR3 match* | `> 21.0` | — | — | **Dust-extincted star (`A_V > 3.5`)** |
| **#39** | `158.742398` | `-58.625701` | — | `18.75` | `+0.99+` | `5351413256639398272` | `19.90` | `0.378` | `~8,628` | **Gum 31 cluster member** |
| **#12** | `158.738579` | `-58.625702` | — | `19.58` | `+1.38` | `5351411779170645760` | `19.25` | `0.370` | `~8,812` | **Gum 31 cluster member** |

*(Note: Tightening the Gaia cone search from `5.0"` to `1.5"` prevented bright neighbor contamination for close pairs such as `#52/#55` and `#44/#32`.)*

## 4.3 Eight Gaia-, Spitzer-, & WISE-Unseen Infrared Detections
Querying **ESA Gaia DR3** (`1.5"` radius) and **NASA/IPAC IRSA** (`Spitzer/GLIMPSE` and `AllWISE`, `3.0"` radius) revealed that **8 out of the 10 reddest Roman sources (80%)** have zero prior optical or mid-infrared counterparts:

| Roman ID | RA (J2000) | Dec (J2000) | `F106` | `F184` | `F213` | `F106 - F213` | `FWHM` | Archival Status | Spatial & Physical Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **#40** | `158.743132` | `-58.625374` | `DROP` | `23.43` | `22.83` | `DROP` | `5.57` | Unseen in all | Brightest `F106` dropout; central dust lane |
| **#36** | `158.744062` | `-58.626572` | `DROP` | `24.76` | `24.42` | `DROP` | `2.47` | Unseen in all | `F106` dropout in tight southern mini-group |
| **#48** | `158.748671` | `-58.625367` | `28.49` | `23.64` | `24.01` | `+4.48` | `4.21` | Unseen in all | Extreme red excess (`+4.48` mag); eastern ridge |
| **#11** | `158.744654` | `-58.626661` | `27.70` | `25.12` | `24.51` | `+3.18` | `2.51` | Unseen in all | Member of tight `#36/#37/#11` group (`~5,300 AU`) |
| **#15** | `158.740706` | `-58.624824` | `26.87` | `23.06` | `24.02` | `+2.86` | `1.95` | Unseen in all | Compact IR source near NW ridge |
| **#13** | `158.743789` | `-58.625710` | `26.99` | `24.41` | `24.46` | `+2.53` | `2.56` | Unseen in all | Embedded inside central dark dust pocket |
| **#04** | `158.744311` | `-58.628110` | `27.04` | `24.13` | `24.77` | `+2.27` | `2.10` | Unseen in all | Isolated `embedded_protostar` candidate (South) |
| **#37** | `158.743793` | `-58.626473` | `25.97` | `23.82` | `23.79` | `+2.17` | `4.54` | Unseen in all | Extended component of `#36/#37/#11` group |

### Key Astrophysical Findings
* **Central Dark Dust Lane:** Nearly all Gaia-unseen detections (`#40`, `#13`, `#37`, `#36`, `#11`, `#04`) cluster inside a low-surface-brightness (`~1.50–1.55 MJy/sr`) foreground molecular dust lane running through the center of the cutout.
* **Sub-Spitzer / Sub-WISE Sensitivity:** Because Roman reaches `23–24.8` AB mag in `F213` (~100× deeper than Spitzer GLIMPSE's ~18 mag limit and AllWISE's ~17 mag limit), these objects represent newly uncovered embedded young stellar objects, brown dwarfs, or dust-obscured background galaxies.
* **Compact Protostellar Core (`#36/#37/#11`):** Sources `#36`, `#37`, and `#11` form a `~2"` grouping (`~5,300 AU` at Gum 31's distance), characteristic of a fragmenting multiple-star nursery.

### Q&A Reference Log (Chapter 4)
* **Q:** *What did the top 10 brightest and reddest rows in `pixel_586797_source_catalog.csv` show?*
  * **A:** Brightest sources span `15.70` to `19.74` AB mag in `F213` (led by neutral-color star `ID #64` at `15.70` mag and diffraction-spike stars `ID #55` and `#32`), while the reddest sources exhibit `F106 - F213` excesses from `+2.17` to `+4.48` mag plus two complete `F106` dropouts (`ID #40` and `ID #36`).
* **Q:** *What did the ESA Gaia DR3 and NASA/IPAC IRSA cross-matches reveal?*
  * **A:** Gaia DR3 confirmed cluster membership (`Plx ≈ 0.362–0.378 mas`, ~8,600–9,000 ly) for `ID #55`, `#39`, and `#12`, showed `ID #23` (`F213=17.42`) is optically hidden (`G > 21`), and confirmed 8 of the 10 reddest sources are unseen in Gaia DR3, Spitzer/GLIMPSE, and AllWISE.

---

# Chapter 5: Open-Science Publishing, GitHub Setup & Privacy Hygiene

## 5.1 Repository Architecture & Documentation Roles
* **`README.md` (Repository Front Door):** Automatically rendered by GitHub on the repository home page. Summarizes installation (`python -m venv roman-env`, `pip install -r requirements.txt`), usage (`roman_pixel_pipeline2.py`, `test_mock_roman_pipeline.py`), embedded 300-DPI composite images (`sample_outputs/`), and a relative link to `[gum31_roman_analysis_report.md](gum31_roman_analysis_report.md)`.
* **`gum31_roman_analysis_report.md` (Scientific Write-Up):** Standalone Markdown research report presenting full catalog tables, Gaia DR3 parallax distances, and IRSA cross-match findings.
* **`requirements.txt`:** Lists core scientific dependencies (`numpy`, `scipy`, `astropy`, `roman-datamodels`, `asdf`, `gwcs`, `astroquery`, `astrocut`, `s3fs`, `reproject`, `photutils`, `pandas`, `matplotlib`).
* **`.gitignore`:** Prevents committing virtual environments (`roman-env/`), multi-hundred-MB telescope mosaics (`*.asdf`, `*.fits`, `mast_downloads/`), working output directories (`roman_pixel_*_outputs/`), and installers (`*.exe`).

## 5.2 Privacy & Security Hygiene Before Pushing
1. **GitHub No-Reply Email:** Enable *"Keep my email addresses private"* in GitHub (`Settings → Emails`) and configure Git locally using `<ID>+<username>@users.noreply.github.com` so personal email addresses are never permanently stamped into commit metadata.
2. **Scrubbing Hardcoded Local Paths:** Scan all `.py` and `.md` files with `Select-String -Path *.py, *.md -Pattern "[A-Za-z]:\\|Users\\"` and replace drive-specific paths (`F:\rdl\...`) with relative paths (`Path(__file__).resolve().parent`).
3. **Filename Case Sensitivity:** Windows is case-insensitive (`README.MD` vs `README.md`), whereas GitHub requires exact lowercase `.md` matching (`git mv -f README.MD README.md`) for links and front-page rendering.

## 5.3 Git Initialization, Authentication & Update Workflow
```powershell
# Initial setup and push
git init -b main
git config --global user.name "Your Name"
git config --global user.email "<ID>+<username>@users.noreply.github.com"
git add .gitignore
git add roman_pixel_pipeline2.py crossmatch.py finder_and_ir_check.py test_mock_roman_pipeline.py README.md requirements.txt gum31_roman_analysis_report.md sample_outputs/
git status
git commit -m "Initial commit: Roman/HST/JWST Carina Nebula cutout pipeline and analysis report"
git remote add origin https://github.com/<username>/roman-carina-cutout-pipeline.git
git push -u origin main

# Subsequent 3-step update cycle
git add <filename>
git commit -m "Describe update"
git push
```

### Q&A Reference Log (Chapter 5)
* **Q:** *Is it presumptuous to share an AI-assisted astronomy pipeline publicly, and is it safe to include personal info?*
  * **A:** Sharing reproducible workflows and public MAST cutouts on GitHub, Reddit, or LinkedIn is actively encouraged in open science—just note AI-assisted development transparently and credit MAST/Gaia/IRSA. Never commit personal emails, hardcoded `C:\Users\` or `F:\` paths, API tokens, or private addresses.
* **Q:** *How do I configure `.gitignore`, authorize Git Credential Manager, link `gum31_roman_analysis_report.md`, and embed images in `README.md`?*
  * **A:** Exclude `roman-env/` and `*.asdf` in `.gitignore`, click *"Sign in with your browser"* → *"Authorize git-ecosystem"* during `git push`, keep both `README.md` (lowercase) and `gum31_roman_analysis_report.md` in the root folder, and embed PNGs from `sample_outputs/` right below the opening summary.

---

# Chapter 6: Command-Line (CLI), PowerShell & LaTeX Scientific Workflows

## 6.1 When to Use CLI vs. GUI in Astrophysics
* **Command Line (CLI) Strengths:** Automating repetitive batch reductions across hundreds of FITS/ASDF exposures, connecting to remote HPC supercomputers via `ssh`, managing Python environments (`venv`/`pip`), chaining utilities with pipes (`|`), and ensuring reproducible referee revisions.
* **GUI Strengths:** Visual inspection of pixel stretches and WCS overlays (`SAOImageDS9`, `Aladin`), interactive plotting (`JupyterLab`), and exploratory layout design.

## 6.2 Windows PowerShell + Python Dual-Pipeline Architecture
In astrophysics on Windows, PowerShell acts as the **orchestration and batch-automation wrapper**, while Python (`Astropy`, `Photutils`, `OpenCV`) and specialized CLI binaries (`FFmpeg`, `Siril CLI`) handle the pixel math:
1. **Deep-Sky Survey Pipeline:** PowerShell iterates over downloaded `.fits`/`.asdf` files (`Get-ChildItem ... | ForEach-Object`), invokes `astro-env\Scripts\python.exe` with CLI flags, logs timestamps (`Add-Content`), and archives outputs.
2. **Lunar & Planetary Lucky-Imaging Pipeline:** PowerShell batch-renames capture videos by timestamp, converts `.mp4`/`.mov` to uncompressed `.ser` via `ffmpeg.exe`, and triggers `siril-cli.exe` or Python deconvolution scripts.

### Course & Certification Evaluation for Scientific PowerShell
* **No Standalone PowerShell Certification Exists:** Enterprise IT exams (Microsoft `AZ-800`, `AZ-104`, `GIAC GCWN`) test Active Directory and cloud administration rather than scientific imaging.
* **Recommended Learning Path:** Pair targeted PowerShell automation lessons (John Savill's Master Class or Coursera's *Practical Windows PowerShell Scripting*) with **Learn Astropy Tutorials** (or Coursera's *Data-driven Astronomy*) and **GitHub Skills**.

## 6.3 Integrated 6-Week CLI + LaTeX Study Plan
Peer review ("refereeing") and preprint sharing on **arXiv (`astro-ph`)** rely on LaTeX typesetting compiled from the terminal and bundled into `.tar.gz` archives:
* **Weeks 1–2 (CLI Foundations — MIT *The Missing Semester* 2026):** Master navigation (`pwd`, `ls -la`, `cd`, `mkdir`), file operations, and data wrangling (`head`, `tail`, `grep`/`Select-String`, `wc -l`, pipes `|`, redirection `>`) on real star catalogs.
* **Weeks 3–4 (Browser LaTeX — *LearnLaTeX.org*):** Learn document structure, inline/aligned equations (`\begin{align}`), figures (`\includegraphics`), tables, and BibTeX citations (`\cite{}`) from NASA ADS.
* **Weeks 5–6 (Local CLI + TeX Integration):** Compile `.tex` locally on Windows via **MiKTeX** (`pdflatex main.tex`, `bibtex main`), bundle arXiv submissions (`tar -czvf submission.tar.gz main.tex figure1.png`), and write automated build scripts.

### Q&A Reference Log (Chapter 6)
* **Q:** *Is the command line always better than a GUI, how is it used in astrophysics, and what are refereeing and arXiv?*
  * **A:** CLI is best for batch automation, remote clusters, and reproducibility, while GUIs win for visual image inspection (DS9/Aladin). Refereeing is anonymous expert peer review before journal publication; arXiv (`astro-ph`) is the open-access preprint server where astronomers share LaTeX manuscripts immediately.
* **Q:** *What paid PowerShell courses or exams exist, and are any tailored to astrophysics image processing?*
  * **A:** Pluralsight offers the deepest multi-course path (~72 hrs) while Coursera offers a faster 3-course specialization (~20 hrs), and no standalone PowerShell certification exam exists. For astrophysics, skip IT exams and use PowerShell as a batch wrapper around Python/Astropy, FFmpeg, and Siril CLI.
* **Q:** *Are MIT's Missing Semester and LearnLaTeX.org free courses, and can I complete the GitHub Skills + core CLI modules in one day?*
  * **A:** Both MIT's *The Missing Semester* (2026 edition) and *LearnLaTeX.org* are completely free and self-paced. Completing the three GitHub Skills modules (~1.5–2 hrs) plus MIT Lectures 1–2 (~3–4 hrs) is realistic in a single 4–6 hour day.

---

# Chapter 7: Notebook Session Extraction, Archiving & Formatting Workflows

## 7.1 Exporting Long AI Mode / Notebook Conversations Without Browser Lag
When long conversation threads take excessive time to load in a browser, three local export methods create fast static archives:

1. **Browser Developer Console (Fastest for Individual Open Sessions):**
   * Open the loaded thread and press `Ctrl + Shift + J` (Windows/Linux) or `Cmd + Option + J` (macOS).
   * Run `copy(document.body.innerText)` to copy 100% of verbatim text onto the clipboard without losing code indentation.
2. **Command-Line Clipboard Dump & Merging:**
   * **Windows PowerShell:** `Get-Clipboard | Out-File -FilePath session_1.md -Encoding utf8`
   * **macOS Terminal:** `pbpaste > session_1.md`
   * **Merge Multiple Chapters:** `Get-Content session_1.md, session_2.md, session_3.md | Out-File combined_sessions.md -Encoding utf8`
3. **Google Takeout (Full Account Activity Archive):**
   * Select **My Activity → Search** in Google Takeout to download `MyActivity.html` or `MyActivity.json`. Note that Takeout exports all Search/AI Mode history chronologically across your entire account rather than isolating a single notebook.

## 7.2 Preserving Layout, Code Formatting & Verbatim Q&A Pairs
* **Plain `.txt` / `.md` vs. Browser Print-to-PDF:** Extracting raw text via `copy(document.body.innerText)` preserves exact Python indentation, mathematical notation, and Markdown tables far more reliably than re-extracting text from browser-printed PDFs.
* **Browser Extensions for One-Click Markdown:** Extensions such as *Copy as Markdown*, *MarkDownload*, or *SingleFile* export rendered DOM pages directly into clean `.md` or self-contained offline `.html` files.

### Q&A Reference Log (Chapter 7)
* **Q:** *Can I export a static copy of all sessions in this notebook so they load faster, and does Google Takeout export only one notebook?*
  * **A:** AI Mode has no built-in "export all notebooks" button, and Google Takeout exports all Search/AI Mode activity across your entire account chronologically. For individual threads, use `Ctrl + P` → *Save as PDF* or the Developer Console command `copy(document.body.innerText)`.
* **Q:** *How do I save raw text or `.md` files directly from the command line without losing any queries, answers, or code formatting?*
  * **A:** Run `copy(document.body.innerText)` in the browser console, then dump your clipboard via PowerShell (`Get-Clipboard | Out-File -FilePath session_1.md -Encoding utf8`) and merge files with `Get-Content` before compiling them into styled Markdown, Word, or PDF documents.

---
