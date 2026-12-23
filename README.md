# Roman Space Telescope WFI Near-Infrared Photometry & Cross-Match Pipeline (Carina Nebula / Gum 31)

[![Python 3.10+](https://shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Roman Pipeline Unit Tests](https://github.com/rzura1991-cmd/roman-carina-cutout-pipeline/actions/workflows/test.yml/badge.svg)](https://github.com/rzura1991-cmd/roman-carina-cutout-pipeline/actions/workflows/test.yml)
[![Build & Release AAS LaTeX Manuscript](https://github.com/rzura1991-cmd/roman-carina-cutout-pipeline/actions/workflows/build-latex.yml/badge.svg)](https://github.com/rzura1991-cmd/roman-carina-cutout-pipeline/actions/workflows/build-latex.yml)
[![GitHub Release](https://shields.io/github/v/release/rzura1991-cmd/roman-carina-cutout-pipeline?color=blue&label=Release)](https://github.com/rzura1991-cmd/roman-carina-cutout-pipeline/releases/latest)
[![DOI](https://shields.io/badge/DOI-10.5281%2Fzenodo.25319472-blue)](https://doi.org)
[![Astropy](https://shields.io/badge/Astropy-Powered-FF5000?logo=astropy&logoColor=white)](https://astropy.org)
[![Archive: MAST](https://shields.io/badge/Archive-MAST%20%7C%20Roman%20L3-0B3D91)](https://stsci.edu)
[![Cross-Match: Gaia DR3 & IRSA](https://shields.io/badge/Cross--Match-Gaia%20DR3%20%7C%20IRSA-2E8B57)](https://esa.int)

**Interactive Browser Cutout Viewer:** [Launch Gum 31 Source Inspector](https://rzura1991-cmd.github.io/roman-carina-cutout-pipeline/web_viewer/)

A reproducible Python astrophysics pipeline for retrieving calibrated **Nancy Grace Roman Space Telescope Wide Field Instrument (WFI)** Level 3 mosaic cutouts (`_coadd.asdf`), performing multi-band WCS alignment, 2D nebular background subtraction, forced Kron AB-magnitude photometry, and multi-archive cross-matching against **ESA Gaia DR3** and **NASA/IPAC IRSA** (Spitzer/GLIMPSE & AllWISE).

---

## Multi-Band Cutout & Finder Preview

| 4-Panel Roman WFI Cutout (`F106` / `F184` / `F213` / `RGB`) | `F213` WCS Finder Chart (Gaia/Spitzer/WISE-Unseen Sources) |
| :---: | :---: |
| ![Multi-Observatory Composite](sample_outputs/pixel_586797_multi_obs_composite.png) | ![Gaia-Unseen Finder Chart](sample_outputs/pixel_586797_gaia_unseen_finder.png) |

---

## Key Capabilities

* **Astrometric & WCS Alignment (`gwcs` -> `RA---TAN`):** Handles non-linear optical camera distortions via `gwcs` boundary slicing before resampling multi-band cutouts onto a shared gnomonic tangent plane (`0.11"/px`).
* **Flux-Conserving Resampling & Nebular Subtraction:** Uses `reproject_adaptive(..., conserve_flux=True)` to preserve physical surface brightness (`MJy/sr`), models steep H II background emission via sigma-clipped `Background2D` meshes, and constructs inverse-variance (`1/σ²`) detection stacks.
* **Calibrated Photometry & YSO Candidate Selection:** Integrates Kron aperture fluxes into Pogson AB magnitudes (`m_AB`), computes `F106 - F213` color indices to isolate dust-reddened Young Stellar Objects (YSOs), and cross-matches detections against *Gaia* DR3 and mid-infrared catalogs.
* **Interactive Browser Cutout Viewer (`web_viewer/`):** Renders high-dynamic-range astronomical arrays onto HTML5 `<canvas>` with non-linear stretches (`asinh` / `ZScale`), `NaN` border masking, source-class filtering (`All`, `YSO`, `Galaxy`, `Star`), and sub-pixel catalog aperture overlays.
* **Offline Reproducibility & CI:** Verified via deterministic mock FITS/ASDF fixtures (`pytest`) and automated GitHub Actions workflows.

---

## Target Field & Observational Summary

* **Complex / Region:** Gum 31 / NGC 3324 (Carina Nebula Star-Forming Complex)
* **Target Coordinates (J2000):** `RA = 158.7438°`, `Dec = -58.6254°`
* **Mosaic Reference:** Roman Adopt-a-Pixel ID `#586797` (Mosaic pixel `x = 31396, y = 13917`)
* **Roman Level 3 Sky-Cell Tile:** `160m57x30y41` (`_coadd.asdf`)
* **Filters Analyzed:** `F106` (`1.06 μm`), `F184` (`1.84 μm`), and `F213` (`2.13 μm`)
* **Cutout Dimensions:** `200 × 200 pixels` (`22.0" × 22.0"` at `0.11"/pixel`)

---

## Key Scientific Findings

1. **Cluster Membership Confirmed via ESA Gaia DR3:** Cross-matching the brightest `F213` detections within `3.0"` confirms three physical Gum 31 cluster stars (`#55`, `#39`, and `#12`) sharing parallaxes of `0.362–0.378 mas` (`~8,600–9,000 ly`), alongside bright star `#23` (`F213 = 17.42 mag`), which is completely obscured at optical wavelengths (`G > 21 mag`, $A_V > 3.5\text{ mag}$).
2. **Eight Archive-Unseen Infrared Candidates:** Querying ESA Gaia DR3 (`1.5"` cone) and NASA/IPAC IRSA (`3.0"` cone across Spitzer/GLIMPSE and AllWISE) reveals **eight faint near-infrared sources** (`F213 = 22.83–24.77 AB mag`, including complete `F106` dropouts `#40` and `#36`) with zero prior optical or mid-infrared detections.
3. **Compact Southern Sub-Grouping:** Sources `#36`, `#37`, and `#11` form a tight `~2"` (`~5,300 AU` at Gum 31's distance) infrared grouping embedded inside a dark dust lane.

For full astrometric and photometric tables, see [`gum31_roman_report.md`](gum31_roman_report.md) and the LaTeX preprint template [`gum31_roman_report.tex`](gum31_roman_report.tex).

---

## Repository Structure

```text
roman-carina-cutout-pipeline/
├── .github/
│   ├── labeler.yml                       # Auto-labels PRs by file path (optional)
│   ├── release.yml                       # Categorized GitHub Release notes configuration
│   └── workflows/
│       ├── auto-label.yml                # PR auto-labeler workflow (optional)
│       ├── test.yml                      # Automated Python unit tests
│       └── build-latex.yml               # Compiles AASTeX PDF + arXiv ZIP & publishes v* releases
├── docs/
│   ├── volume-1/                         # Roman Space Telescope Master Book — Volume I
│   ├── volume-2/                         # Roman Space Telescope Master Book — Volume II
│   └── merging-files-powershell-guide/   # Merging Markdown Files with PowerShell
├── roman_pixel_pipeline2.py              # MAST query, boundary-safe gwcs slicing, reproject, Background2D & Kron photometry
├── crossmatch.py                         # ESA Gaia DR3 TAP cone search & parallax distance estimation
├── finder_and_ir_check.py                # Spitzer/GLIMPSE & AllWISE IRSA check + WCS finder chart
├── test_mock_roman_pipeline.py           # Offline unit test suite using synthetic ASDF/FITS cutouts
├── requirements.txt                      # Pinned Python dependencies
├── build_aas_paper.ps1                   # Local 4-pass AASTeX + BibTeX + -EmbedBbl arXiv packager
├── gum31_roman_aas.tex                   # Official AASTeX v7.0.1 two-column manuscript
├── gum31_roman_report.md                 # Full scientific write-up and photometric catalog tables
├── references.bib                        # NASA ADS BibTeX entries (Roman WFI, Gaia DR3, GLIMPSE, WISE, Astropy)
├── CITATION.cff                          # GitHub & Zenodo software citation metadata
├── .zenodo.json                          # Custom Zenodo community, keywords & related identifiers
├── sample_outputs/                       # Generated PNG figures and CSV catalogs
│   ├── pixel_586797_multi_obs_composite.png
│   └── pixel_586797_gaia_unseen_finder.png
└── web_viewer/                           # Interactive JS/HTML5 canvas cutout & source inspector
    ├── index.html                        # Flexbox UI layout & fixed-height JSON metadata panel
    ├── viewer.js                         # FITS-to-canvas overlay, gold reticle & Web Audio pitch
    ├── sources.json                      # Browser-safe Gum 31 catalog export (47 sources)
    └── cutout_f213.png                   # Asinh-stretched Roman WFI F213 cutout (200x200 px)
```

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
pytest test_mock_roman_pipeline.py -v
```

### 4. Compile AASTeX Manuscript & arXiv Bundle Locally
```powershell
.\build_aas_paper.ps1 -TexFile "gum31_roman_aas.tex" -EmbedBbl -CleanAux
```

---

## Methodology Overview

* **Tile Discovery:** Queries MAST for Level 3 `_coadd.asdf` mosaics overlapping `(158.7438°, -58.6254°)` and validates footprint coverage using spherical `s_region` polygons and `gwcs` bounding boxes.
* **Alignment & Background Modeling:** Resamples `200 × 200 px` cutouts onto a shared tangent-plane WCS (`reproject_adaptive`) and models diffuse H II gas emission using `photutils.background.Background2D`.
* **Detection & AB Calibration:** Extracts sources from an inverse-variance weighted `F184 + F213` stack (`SNR >= 2.6`, `N_pix >= 8`) and converts surface brightness ($\mathrm{MJy\,sr^{-1}}$) inside Kron apertures into AB magnitudes via $m_{\mathrm{AB}} = -2.5 \log_{10}(F_\nu / 1\,\mathrm{Jy}) + 8.90$.

---

## Pedagogical & Scientific Framework

This repository and its accompanying technical curriculum are structured around **Kolb’s Experiential Learning Cycle** (Kolb, 1984), **Constructionist Software Engineering** (Papert, 1991), and **Cognitive Apprenticeship** (Collins, Brown, & Newman, 1989). Rather than separating astrophysical theory from software implementation, each stage pairs empirical experiments (`roman_pixel_pipeline2.py` benchmarks and HTML5 `<canvas>` rendering diagnostics in `web_viewer/`) with explicit mathematical derivations ($\Omega_{\mathrm{px}}$, inverse-variance weighting, Pogson's AB magnitude scale, and power-law extinction), comparative algorithm audits, and iterative peer-teaching defenses—ensuring that every computational choice is both experimentally verified and mathematically grounded.

---

## Data & Software Acknowledgments

* **MAST / STScI:** Nancy Grace Roman Space Telescope Wide Field Instrument (WFI) Level 3 mosaic data obtained from the Mikulski Archive for Space Telescopes.
* **ESA Gaia DR3:** Astrometric parallaxes and $G$-band photometry from the European Space Agency Gaia Archive (`gaiadr3.gaia_source`).
* **NASA/IPAC IRSA:** Mid-infrared cross-matching against Spitzer/GLIMPSE and AllWISE catalogs.
* **Core Libraries:** `astropy`, `roman_datamodels`, `gwcs`, `reproject`, `photutils`, `astroquery`, `numpy`, and `matplotlib`.

---

## Project Documentation & Guides

Complete technical documentation, pipeline walkthroughs, and automation guides are organized inside [`docs/`](docs/):

| Guide | Folder | Contents |
| :--- | :--- | :--- |
| **Roman Space Telescope Master Book — Volume I** | [`docs/volume-1/`](docs/volume-1/) | Roman data levels (`L0–L5`), WCS, coronagraphy, and Carina Nebula photometry (`PDF`, `MD`, `IPYNB`) |
| **Roman Space Telescope Master Book — Volume II** | [`docs/volume-2/`](docs/volume-2/) | Git workflows, CI/CD, scientific LaTeX reporting, and PowerShell automation (`PDF`, `MD`, `IPYNB`) |
| **Merging Markdown Files with PowerShell** | [`docs/merging-files-powershell-guide/`](docs/merging-files-powershell-guide/) | UTF-8 file concatenation recipes, `-Raw` spacing rules, and reusable snippets (`PDF`, `MD`, `IPYNB`) |

---

## Disclaimer

* **No Official Affiliation:** This repository is an independent open-source research and educational project. It is not officially affiliated with, endorsed by, or maintained by NASA, the Space Telescope Science Institute (STScI), or the Nancy Grace Roman Space Telescope mission teams.
* **Simulated & Pre-Flight Data Products:** Prior to public on-sky Roman commissioning data releases, pipeline outputs, benchmarks, and browser viewer demonstrations are derived from simulated Level 3 (`_coadd.asdf`) data products (such as Roman TROVE / OpenUniverse simulations) and synthetic test fixtures. Photometric catalogs, background models, and Young Stellar Object (YSO) classifications reflect simulated inputs and should not be cited as observational measurements of Gum 31.
* **AI-Assisted Workflow Transparency:** In accordance with open-source and Google Summer of Code (GSoC) transparency guidelines, generative AI tools were used strictly as a pedagogical tutor and drafting aid for boilerplate scaffolding, code audits, and documentation refinement. All architectural decisions, astrophysical derivations, test suites, and benchmark outputs are independently verified and maintained by the author.
* **No Warranty:** The software and documentation are provided *"as is"*, without warranty of any kind, for educational, prototyping, and methodological evaluation purposes. Users applying these workflows to scientific analyses are responsible for independently validating astrometric, photometric, and flux-calibration accuracy.

---

## Selected References

* Collins, A., Brown, J. S., & Newman, S. E. (1989). *Cognitive Apprenticeship: Teaching the Crafts of Reading, Writing, and Mathematics*. In L. B. Resnick (Ed.), *Knowing, Learning, and Instruction* (pp. 453–494). Lawrence Erlbaum Associates.
* Kolb, D. A. (1984). *Experiential Learning: Experience as the Source of Learning and Development*. Prentice-Hall.
* Papert, S. (1991). *Situating Constructionism*. In I. Harel & S. Papert (Eds.), *Constructionism* (pp. 1–11). Ablex Publishing.
* Pössel, M. (2019). *A Beginner's Guide to Working with Astronomical Data*. *arXiv:1905.13189*.
