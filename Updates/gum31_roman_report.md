# Multi-Observatory Infrared Analysis of Carina Nebula / Gum 31 (Roman WFI Pixel #586797)

**Repository:** `rzura1991-cmd/roman-carina-cutout-pipeline`  
**Target Region:** Gum 31 / NGC 3324 (Carina Nebula Complex)  
**Target Center (J2000):** `RA = 158.7438°`, `Dec = -58.6254°` (Roman Mosaic Pixel `x = 31396, y = 13917`, Adopt-a-Pixel ID `#586797`)  
**Roman Level 3 Sky-Cell Tile:** `160m57x30y41` (`_coadd.asdf`)  
**Cutout Dimensions:** `200 × 200 pixels` (`22.0" × 22.0"` at `0.11"/pixel`)  

---

## 1. Scientific Overview

Dense dust lanes inside the Carina Nebula / Gum 31 H II star-forming complex heavily obscure optical light while remaining transparent at near-infrared wavelengths (`1–2.5 µm`). Using calibrated Nancy Grace Roman Space Telescope Wide Field Instrument (WFI) Level 3 mosaic data across three filters—**F106 (`1.06 µm`)**, **F184 (`1.84 µm`)**, and **F213 (`2.13 µm`)**—this pipeline performs WCS reprojection, 2D nebular background subtraction, forced Kron AB-magnitude photometry, and cross-matching against **ESA Gaia DR3** and **NASA/IPAC IRSA** (Spitzer/GLIMPSE & AllWISE).

---

## 2. Reduction & Photometry Pipeline

1. **MAST Footprint & Tile Matching:** Queries MAST for Level 3 `_coadd.asdf` mosaics overlapping `(158.7438°, -58.6254°)` and verifies spatial coverage via `s_region` polygons and `gwcs` bounding boxes, isolating sky-cell `160m57x30y41`.
2. **WCS Alignment & Nebular Background Subtraction:** Extracts `200 × 200 px` cutouts (`Cutout2D`), aligns all bands onto a common tangent-plane grid (`reproject_adaptive`), and subtracts spatially varying ionized gas emission using a 2D $\sigma$-clipped median background model (`photutils.background.Background2D`).
3. **Detection Stack & AB-Magnitude Calibration:** Builds an inverse-variance weighted `F184 + F213` detection image (`SNR >= 2.6`, `N_pix >= 8`) to capture red sources invisible in F106. Surface-brightness pixels ($I_\nu$ in $\mathrm{MJy\,sr^{-1}}$) are multiplied by pixel solid angle $\Omega_{\mathrm{pix}}$ ($\mathrm{sr\,pixel^{-1}}$) inside forced Kron apertures and converted to AB magnitudes:
   $$m_{\mathrm{AB}} = -2.5 \log_{10}\left(\frac{F_\nu}{1\,\mathrm{Jy}}\right) + 8.90$$
4. **Morphological & Extinction Classification:**
   - **`point_star`**: Compact stellar sources or bright diffraction-spike stars (`F213 < 20.5 mag`, ellipticity `e < 0.45`).
   - **`embedded_protostar`**: Extreme red excess (`F106 - F213 >= 1.5 mag`) or complete F106 non-detection (`DROP`).
   - **`candidate_galaxy`**: Faint extended background galaxies (`FWHM > 2.4 px`, `e < 0.65`, `20.5 <= F213 < 25.2 mag`).

---

## 3. Output Visuals

- **4-Panel Multi-Filter Composite (`sample_outputs/pixel_586797_multi_obs_composite.png`):** Compares F106 (`1.06 µm`), F184 (`1.84 µm`), F213 (`2.13 µm`), and a false-color RGB composite, showing dust-extincted stars emerging inside the central dark cavity.
- **Gaia-Unseen Finder Chart (`sample_outputs/pixel_586797_gaia_unseen_finder.png`):** WCS-annotated F213 map highlighting F106 dropouts (cyan circles) and extreme red-excess candidates (`F106 - F213 > +2.1 mag`, green circles).

---

## 4. Table 1: ESA Gaia DR3 Astrometric & Distance Cross-Match

Cross-matching the brightest F213 detections against `gaiadr3.gaia_source` (`3.0"` radius) confirms **three physical Gum 31 cluster members** sharing parallaxes of `0.362–0.378 mas` (`~8,600–9,000 ly`), alongside bright star `#23` (`F213 = 17.42 mag`), which is completely blocked in optical light (`G > 21 mag`).

| Roman ID | RA (J2000) | Dec (J2000) | F213 (AB mag) | Gaia DR3 Source ID | Gaia $G$ (mag) | Parallax $\varpi$ (mas) | Est. Distance (ly) | Physical Interpretation |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **#64** | 158.738701 | -58.622509 | 15.70 | `5351413325358879232` | 19.70 | 0.082 | ~39,870 | Distant halo / background star |
| **#55** | 158.741927 | -58.624087 | 16.50 | `5351413256639399552` | 19.81 | 0.362 | ~9,012 | **Gum 31 cluster member** |
| **#32** | 158.747078 | -58.626569 | 17.17 | `5351413256661625344` | 17.28 | 0.247 | ~13,180 | Background Galactic disk star |
| **#23** | 158.741112 | -58.628320 | 17.42 | *No Gaia DR3 match* | >21.0 | — | — | **Heavily dust-extincted star ($A_V > 3.5$)** |
| **#39** | 158.742398 | -58.625701 | 18.75 | `5351413256639398272` | 19.90 | 0.378 | ~8,628 | **Gum 31 cluster member** |
| **#12** | 158.738579 | -58.625702 | 19.58 | `5351411779170645760` | 19.25 | 0.370 | ~8,812 | **Gum 31 cluster member** |

---

## 5. Table 2: Eight Gaia-, Spitzer/GLIMPSE-, and AllWISE-Unseen Infrared Candidates

Cross-checking the ten reddest detections against ESA Gaia DR3 (`1.5"` radius) and NASA/IPAC IRSA (`3.0"` radius across Spitzer/GLIMPSE and AllWISE) reveals **eight faint infrared sources** with zero prior optical or mid-infrared detections. Sources `#36`, `#37`, and `#11` form a compact southern sub-grouping spanning `~2"` (`~5,300 AU` at Gum 31's distance).

| ID | RA (J2000) | Dec (J2000) | F106 (mag) | F184 (mag) | F213 (mag) | F106 - F213 | FWHM (px) | Spatial / Morphological Notes |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **#40** | 158.743132 | -58.625374 | `DROP` | 23.43 | 22.83 | `DROP` | 5.57 | Brightest F106 dropout; central dust lane |
| **#36** | 158.744062 | -58.626572 | `DROP` | 24.76 | 24.42 | `DROP` | 2.47 | F106 dropout in tight southern mini-group |
| **#48** | 158.748671 | -58.625367 | 28.49 | 23.64 | 24.01 | +4.48 | 4.21 | Extreme red excess (`+4.48 mag`); eastern ridge |
| **#11** | 158.744654 | -58.626661 | 27.70 | 25.12 | 24.51 | +3.18 | 2.51 | Member of tight `#36/#37/#11` group (`~5,300 AU`) |
| **#15** | 158.740706 | -58.624824 | 26.87 | 23.06 | 24.02 | +2.86 | 1.95 | Compact infrared source near NW ridge |
| **#13** | 158.743789 | -58.625710 | 26.99 | 24.41 | 24.46 | +2.53 | 2.56 | Embedded inside central dark dust pocket |
| **#04** | 158.744311 | -58.628110 | 27.04 | 24.13 | 24.77 | +2.27 | 2.10 | Isolated `embedded_protostar` candidate (South) |
| **#37** | 158.743793 | -58.626473 | 25.97 | 23.82 | 23.79 | +2.17 | 4.54 | Extended component of `#36/#37/#11` group |

---

## 6. Reproducible Execution Commands (Windows PowerShell)

```powershell
# 1. Activate Python virtual environment
.\roman-env\Scripts\Activate.ps1

# 2. Run Roman Level 3 cutout, background subtraction, and forced photometry
python roman_pixel_pipeline2.py

# 3. Run ESA Gaia DR3 astrometric cross-matching
python crossmatch.py

# 4. Run Spitzer/GLIMPSE + AllWISE checks and generate WCS finder chart
python finder_and_ir_check.py
```

---

## 7. Data Acknowledgments

- **MAST / STScI:** Nancy Grace Roman Space Telescope Wide Field Instrument (WFI) Level 3 mosaic data retrieved from the Mikulski Archive for Space Telescopes.
- **ESA Gaia DR3:** Astrometric parallaxes and $G$-band photometry queried via the European Space Agency Gaia Archive (`gaiadr3.gaia_source`).
- **NASA/IPAC IRSA:** Mid-infrared cross-checks queried against Spitzer/GLIMPSE and AllWISE catalogs.
