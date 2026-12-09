# Multi-Band Infrared Cutout & Photometry Pipeline (Roman / HST / JWST)

A reproducible Python pipeline for querying public space telescope data from the **Mikulski Archive for Space Telescopes (MAST)**, aligning multi-filter near-infrared mosaics onto a shared World Coordinate System (WCS) grid, and performing forced AB-magnitude photometry to identify dust-embedded protostars and background galaxies.

Tested on a `200 × 200` pixel (`22" × 22"`) cutout centered in the **Carina Nebula / Gum 31** star-forming region (`RA = 158.7438°`, `Dec = -58.6254°`).

* **Full Scientific Write-Up & Catalog Tables:** See [gum31_roman_analysis_report.md](gum31_roman_analysis_report.md) for the complete analysis of Carina Nebula / Gum 31 (`Pixel #586797`), including **ESA Gaia DR3** parallax confirmations and **NASA/IPAC IRSA** (`Spitzer/GLIMPSE`, `AllWISE`) cross-matches.

![Carina Nebula Multi-Filter Composite](sample_outputs/pixel_586797_multi_obs_composite.png)

![Gaia-Unseen Infrared Finder Chart](sample_outputs/pixel_586797_gaia_unseen_finder.png)


---

## Key Features

* **Automated Sky-Cell Footprint Matching:** Queries MAST for Level 3 `_coadd.asdf` mosaics across `F106` (`1.06 µm`), `F184` (`1.84 µm`), and `F213` (`2.13 µm`), evaluating `gwcs` bounds across candidate tiles to isolate the exact sky cell covering target coordinates.
* **Multi-Observatory Alignment:** Resamples overlapping **Hubble (`HST`)** and **Webb (`JWST`)** FITS mosaics onto Roman's `0.11"/px` native plate scale via flux-conserving `reproject_adaptive`.
* **Inverse-Variance Detection & Forced Photometry:** Subtracts diffuse nebular emission with `photutils.background.Background2D`, builds a deep `F184 + F213` detection stack, and extracts forced Kron AB magnitudes across all bands.
* **Extinction-Based Source Classification:** Flags heavily dust-reddened sources and `F106` dropouts (`F106 − F213 ≥ 1.5` mag) as embedded protostar candidates alongside compact foreground stars and extended background galaxies.
* **Multi-Format Scientific Exports:**
  * `*_multi_obs_aligned.fits` — WCS-aligned multi-extension FITS cube
  * `*_source_catalog.csv` — Coordinates, morphological metrics (`FWHM`, ellipticity), and AB magnitudes
  * `*_sources.reg` — Color-coded FK5 region overlay for **SAOImageDS9** and **Aladin**
  * `*_multi_obs_composite.png` — 4-panel comparison contrasting short-wavelength extinction (`F106`), long-wavelength penetration (`F213`), detection apertures, and a multi-band RGB composite

---

## Repository Structure

```text
├── roman_pixel_pipeline2.py        # Main MAST query, WCS alignment & photometry pipeline
├── test_mock_roman_pipeline.py     # Offline synthetic 5-band test script (no archive required)
├── requirements.txt                # Python 3.11 / 3.12 dependencies
└── sample_outputs/                 # Example PNG composite, catalog CSV, and DS9 .reg file
```

---

## Quick Start

### 1. Environment Setup (Python 3.11 or 3.12)
```bash
python -m venv roman-env
# Windows PowerShell:
.\roman-env\Scripts\Activate.ps1
# macOS / Linux:
source roman-env/bin/activate

pip install -r requirements.txt
```

### 2. Verify Locally with Synthetic Data
Run the offline test script to verify `Background2D` subtraction, `photutils` segmentation, and DS9 region generation without downloading archive mosaics:
```bash
python test_mock_roman_pipeline.py
```

### 3. Run Against Live MAST Data
```bash
python roman_pixel_pipeline2.py
```

---

## Methodology & Notes

* **Surface Brightness to AB Magnitude:** Roman Level 3 data arrays in `MJy/sr` are converted to flux density per pixel using the local pixel solid angle (`sr/px`) before computing `m_AB = -2.5 log10(F_Jy) + 8.90`.
* **Development Note:** Built and refined iteratively using Python scientific libraries (`astropy`, `roman_datamodels`, `gwcs`, `reproject`, `photutils`, `astroquery`) with AI-assisted coding workflows.

---

## Data Acknowledgments

* Observational data retrieved from the **Mikulski Archive for Space Telescopes (MAST)** at the Space Telescope Science Institute (STScI).