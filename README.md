# Roman Space Telescope WFI Near-Infrared Photometry & Cross-Match Pipeline (Carina Nebula / Gum 31)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Roman Pipeline Unit Tests](https://github.com/rzura1991-cmd/roman-carina-cutout-pipeline/actions/workflows/test.yml/badge.svg)](https://github.com/rzura1991-cmd/roman-carina-cutout-pipeline/actions/workflows/test.yml)
[![GitHub release](https://img.shields.io/github/v/release/rzura1991-cmd/roman-carina-cutout-pipeline?color=blue&label=Release)](https://github.com/rzura1991-cmd/roman-carina-cutout-pipeline/releases/latest) [![Astropy](https://img.shields.io/badge/Astropy-Powered-FF5000?logo=astropy&logoColor=white)](https://www.astropy.org/)
[![DOI](https://zenodo.org)](https://doi.org)
[![Astropy](https://shields.io)](https://astropy.org)
[![Archive: MAST](https://img.shields.io/badge/Archive-MAST%20%7C%20Roman%20L3-0B3D91)](https://mast.stsci.edu/)
[![Cross-Match: Gaia DR3 & IRSA](https://img.shields.io/badge/Cross--Match-Gaia%20DR3%20%7C%20IRSA-2E8B57)](https://gea.esac.esa.int/archive/)

A reproducible Python astrophysics pipeline for retrieving calibrated **Nancy Grace Roman Space Telescope Wide Field Instrument (WFI)** Level 3 mosaic cutouts (`_coadd.asdf`), performing multi-band WCS alignment, 2D nebular background subtraction, forced Kron AB-magnitude photometry, and multi-archive cross-matching against **ESA Gaia DR3** and **NASA/IPAC IRSA** (Spitzer/GLIMPSE & AllWISE).

### Latest Compiled Manuscript & arXiv Submission Bundle

* **AAS Manuscript PDF (`gum31_roman_aas.pdf`):** [Download Latest Release PDF](https://github.com)
* **arXiv Submission Bundle (`gum31_roman_aas_arxiv_bundle.zip`):** [Download Latest arXiv ZIP](https://github.com) *(standalone `*_arxiv.tex` with embedded `.bbl` references + 300-DPI figures)*
* **Zenodo Archive (`10.5281/zenodo.25319472`):** [View Permanent Citable Record](https://doi.org)

### Latest Compiled Manuscript & arXiv Submission Bundle

* **AAS Manuscript PDF (`gum31_roman_aas.pdf`):** [Download Latest Release PDF](https://github.com)
* **arXiv Submission Bundle (`gum31_roman_aas_arxiv_bundle.zip`):** [Download Latest arXiv ZIP](https://github.com) *(standalone `*_arxiv.tex` with embedded `.bbl` references + 300-DPI figures)*
* **Zenodo Archive (`10.5281/zenodo.25319472`):** [View Permanent Citable Record](https://doi.org)

---

## Multi-Band Cutout & Finder Preview

| 4-Panel Roman WFI Cutout (`F106` / `F184` / `F213` / `RGB`) | `F213` WCS Finder Chart (Gaia/Spitzer/WISE-Unseen Sources) |
| :---: | :---: |
| ![Multi-Observatory Composite](sample_outputs/pixel_586797_multi_obs_composite.png) | ![Gaia-Unseen Finder Chart](sample_outputs/pixel_586797_gaia_unseen_finder.png) |

### Latest Compiled Manuscript & arXiv Submission Bundle

* **AAS Manuscript PDF (`gum31_roman_aas.pdf`):** [Download Latest Release PDF](https://github.com)
* **arXiv Submission Bundle (`gum31_roman_aas_arxiv_bundle.zip`):** [Download Latest arXiv ZIP](https://github.com) *(standalone `*_arxiv.tex` with embedded `.bbl` references + 300-DPI figures)*
* **Zenodo Archive (`10.5281/zenodo.25319472`):** [View Permanent Citable Record](https://doi.org)

---

## Target Field & Observational Summary

* **Complex / Region:** Gum 31 / NGC 3324 (Carina Nebula Star-Forming Complex)
* **Target Coordinates (J2000):** `RA = 158.7438Ã‚°`, `Dec = -58.6254Ã‚°`
* **Mosaic Reference:** Roman Adopt-a-Pixel ID `#586797` (Mosaic pixel `x = 31396, y = 13917`)
* **Roman Level 3 Sky-Cell Tile:** `160m57x30y41` (`_coadd.asdf`)
* **Filters Analyzed:** `F106` (`1.06 Ã‚Âµm`), `F184` (`1.84 Ã‚Âµm`), and `F213` (`2.13 Ã‚Âµm`)
* **Cutout Dimensions:** `200 Ãƒ— 200 pixels` (`22.0" Ãƒ— 22.0"` at `0.11"/pixel`)

### Latest Compiled Manuscript & arXiv Submission Bundle

* **AAS Manuscript PDF (`gum31_roman_aas.pdf`):** [Download Latest Release PDF](https://github.com)
* **arXiv Submission Bundle (`gum31_roman_aas_arxiv_bundle.zip`):** [Download Latest arXiv ZIP](https://github.com) *(standalone `*_arxiv.tex` with embedded `.bbl` references + 300-DPI figures)*
* **Zenodo Archive (`10.5281/zenodo.25319472`):** [View Permanent Citable Record](https://doi.org)

---

## Key Scientific Findings

1. **Cluster Membership Confirmed via ESA Gaia DR3:** Cross-matching the brightest `F213` detections within `3.0"` confirms three physical Gum 31 cluster stars (`#55`, `#39`, and `#12`) sharing parallaxes of `0.362-0.378 mas` (`~8,600-9,000 ly`), alongside bright star `#23` (`F213 = 17.42 mag`), which is completely obscured at optical wavelengths (`G > 21 mag`, $A_V > 3.5\text{ mag}$).
2. **Eight Archive-Unseen Infrared Candidates:** Querying ESA Gaia DR3 (`1.5"` cone) and NASA/IPAC IRSA (`3.0"` cone across Spitzer/GLIMPSE and AllWISE) reveals **eight faint near-infrared sources** (`F213 = 22.83-24.77 AB mag`, including complete `F106` dropouts `#40` and `#36`) with zero prior optical or mid-infrared detections.
3. **Compact Southern Sub-Grouping:** Sources `#36`, `#37`, and `#11` form a tight `~2"` (`~5,300 AU` at Gum 31's distance) infrared grouping embedded inside a dark dust lane.

For full astrometric and photometric tables, see [`gum31_roman_report.md`](gum31_roman_report.md) and the LaTeX preprint template [`gum31_roman_report.tex`](gum31_roman_report.tex).

### Latest Compiled Manuscript & arXiv Submission Bundle

* **AAS Manuscript PDF (`gum31_roman_aas.pdf`):** [Download Latest Release PDF](https://github.com)
* **arXiv Submission Bundle (`gum31_roman_aas_arxiv_bundle.zip`):** [Download Latest arXiv ZIP](https://github.com) *(standalone `*_arxiv.tex` with embedded `.bbl` references + 300-DPI figures)*
* **Zenodo Archive (`10.5281/zenodo.25319472`):** [View Permanent Citable Record](https://doi.org)

---

## Repository Structure

```text
roman-carina-cutout-pipeline/
|-- roman_pixel_pipeline2.py      # MAST query, Cutout2D, reproject, Background2D & Kron photometry
|-- crossmatch.py                 # ESA Gaia DR3 TAP cone search & parallax distance estimation
|-- finder_and_ir_check.py        # Spitzer/GLIMPSE & AllWISE IRSA check + WCS finder chart
|-- test_mock_roman_pipeline.py   # Offline unit test suite using synthetic ASDF/FITS cutouts
|-- requirements.txt              # Pinned Python dependencies
|-- references.bib                # NASA ADS BibTeX entries (Roman WFI, Gaia DR3, Astropy, Photutils)
|-- gum31_roman_report.md         # Full scientific write-up and photometric catalog tables
|-- gum31_roman_report.tex        # Ready-to-compile AASTeX / LaTeX two-column preprint
|-- gum31_roman_report.pdf        # Compiled PDF preprint report
`-- sample_outputs/               # Generated PNG figures and CSV catalogs
    |-- pixel_586797_multi_obs_composite.png
    `-- pixel_586797_gaia_unseen_finder.png
```


roman-carina-cutout-pipeline/
├── .github/
│   ├── release.yml                       # Categorized GitHub Release notes configuration
│   └── workflows/
│       ├── test.yml                      # Automated Python unit tests
│       └── build-latex.yml               # Compiles AASTeX PDF + arXiv ZIP & publishes v* releases
├── roman_pixel_pipeline2.py              # MAST query, Cutout2D, reproject, Background2D & Kron photometry
├── crossmatch.py                         # ESA Gaia DR3 TAP cone search & parallax distance estimation
├── finder_and_ir_check.py                # Spitzer/GLIMPSE & AllWISE IRSA check + WCS finder chart
├── test_mock_roman_pipeline.py           # Offline unit test suite using synthetic ASDF/FITS cutouts
├── build_aas_paper.ps1                   # Local 4-pass AASTeX + BibTeX + -EmbedBbl arXiv packager
├── gum31_roman_aas.tex                   # Official AASTeX v7.0.1 two-column manuscript
├── references.bib                        # NASA ADS BibTeX entries (Roman WFI, Gaia DR3, GLIMPSE, WISE, Astropy)
├── CITATION.cff                          # GitHub & Zenodo software citation metadata
├── .zenodo.json                          # Custom Zenodo community, keywords & related identifiers
└── sample_outputs/                       # Generated PNG figures and CSV catalogs
    ├── pixel_586797_multi_obs_composite.png
    └── pixel_586797_gaia_unseen_finder.png



### Latest Compiled Manuscript & arXiv Submission Bundle

* **AAS Manuscript PDF (`gum31_roman_aas.pdf`):** [Download Latest Release PDF](https://github.com)
* **arXiv Submission Bundle (`gum31_roman_aas_arxiv_bundle.zip`):** [Download Latest arXiv ZIP](https://github.com) *(standalone `*_arxiv.tex` with embedded `.bbl` references + 300-DPI figures)*
* **Zenodo Archive (`10.5281/zenodo.25319472`):** [View Permanent Citable Record](https://doi.org)

---

## Quickstart (Windows PowerShell)

### 1. Clone & Set Up Virtual Environment
```powershell
git clone https://github.com/rzura1991-cmd/roman-carina-cutout-pipeline.git
cd roman-carina-cutout-pipeline

python -m venv roman-env
.\roman-env\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Run the Full Pipeline
```powershell
# Step 1: Download/align Roman L3 cutouts, subtract nebular background, and run photometry
python roman_pixel_pipeline2.py

# Step 2: Cross-match bright detections against ESA Gaia DR3
python crossmatch.py

# Step 3: Check red detections against Spitzer/GLIMPSE & AllWISE and render WCS finder chart
python finder_and_ir_check.py
```

### 3. Run Offline Verification Tests
```powershell
python test_mock_roman_pipeline.py
```

### 4. Compile AASTeX Manuscript & arXiv Bundle Locally
```powershell
.\build_aas_paper.ps1 -TexFile "gum31_roman_aas.tex" -EmbedBbl -CleanAux
```

### Latest Compiled Manuscript & arXiv Submission Bundle

* **AAS Manuscript PDF (`gum31_roman_aas.pdf`):** [Download Latest Release PDF](https://github.com)
* **arXiv Submission Bundle (`gum31_roman_aas_arxiv_bundle.zip`):** [Download Latest arXiv ZIP](https://github.com) *(standalone `*_arxiv.tex` with embedded `.bbl` references + 300-DPI figures)*
* **Zenodo Archive (`10.5281/zenodo.25319472`):** [View Permanent Citable Record](https://doi.org)

---

## Methodology Overview

* **Tile Discovery:** Queries MAST for Level 3 `_coadd.asdf` mosaics overlapping `(158.7438Ã‚°, -58.6254Ã‚°)` and validates footprint coverage using spherical `s_region` polygons and `gwcs` bounding boxes.
* **Alignment & Background Modeling:** Resamples `200 Ãƒ— 200 px` cutouts onto a shared tangent-plane WCS (`reproject_adaptive`) and models diffuse H II gas emission using `photutils.background.Background2D`.
* **Detection & AB Calibration:** Extracts sources from an inverse-variance weighted `F184 + F213` stack (`SNR >= 2.6`, `N_pix >= 8`) and converts surface brightness ($\mathrm{MJy\,sr^{-1}}$) inside Kron apertures into AB magnitudes via $m_{\mathrm{AB}} = -2.5 \log_{10}(F_\nu / 1\,\mathrm{Jy}) + 8.90$.

### Latest Compiled Manuscript & arXiv Submission Bundle

* **AAS Manuscript PDF (`gum31_roman_aas.pdf`):** [Download Latest Release PDF](https://github.com)
* **arXiv Submission Bundle (`gum31_roman_aas_arxiv_bundle.zip`):** [Download Latest arXiv ZIP](https://github.com) *(standalone `*_arxiv.tex` with embedded `.bbl` references + 300-DPI figures)*
* **Zenodo Archive (`10.5281/zenodo.25319472`):** [View Permanent Citable Record](https://doi.org)

---

## Data & Software Acknowledgments

* **MAST / STScI:** Nancy Grace Roman Space Telescope Wide Field Instrument (WFI) Level 3 mosaic data obtained from the Mikulski Archive for Space Telescopes.
* **ESA Gaia DR3:** Astrometric parallaxes and $G$-band photometry from the European Space Agency Gaia Archive (`gaiadr3.gaia_source`).
* **NASA/IPAC IRSA:** Mid-infrared cross-matching against Spitzer/GLIMPSE and AllWISE catalogs.
* **Core Libraries:** `astropy`, `roman_datamodels`, `gwcs`, `reproject`, `photutils`, `astroquery`, `numpy`, and `matplotlib`.

## 📚 Project Documentation & Guides

Complete technical documentation, pipeline walkthroughs, and automation guides are organized inside [`docs/`](docs/):

| Guide | Folder | Contents |
| :--- | :--- | :--- |
| **Roman Space Telescope Master Book — Volume I** | [`docs/volume-1/`](docs/volume-1/) | Roman data levels (`L0–L5`), WCS, coronagraphy, and Carina Nebula photometry (`PDF`, `MD`, `IPYNB`) |
| **Roman Space Telescope Master Book — Volume II** | [`docs/volume-2/`](docs/volume-2/) | Git workflows, CI/CD, scientific LaTeX reporting, and PowerShell automation (`PDF`, `MD`, `IPYNB`) |
| **Merging Markdown Files with PowerShell** | [`docs/merging-files-powershell-guide/`](docs/merging-files-powershell-guide/) | UTF-8 file concatenation recipes, `-Raw` spacing rules, and reusable snippets (`PDF`, `MD`, `IPYNB`) |
