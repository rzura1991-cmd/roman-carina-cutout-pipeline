# Multi-Observatory Infrared Analysis of Carina Nebula / Gum 31 (Roman Pixel #586797)

**Date:** December 2026  
**Target Region:** Carina Nebula Complex / Gum 31 (`NGC 3324`)  
**Adopt a Pixel ID:** `#586797` (Mosaic Coordinates: `x = 31396, y = 13917`)  
**Cutout Center (J2000):** `RA = 158.7438°` (`10h 34m 58.51s`), `Dec = -58.6254°` (`-58° 37' 31.4"`)  
**Field of View:** `200 × 200` pixels (`22.0" × 22.0"` at `0.11"/px`)  
**Matched Roman Level 3 Sky-Cell Tile:** `160m57x30y41` (`F106`, `F184`, `F213`)

---

## 1. Executive Summary

Using a custom Python pipeline built with `roman_datamodels`, `gwcs`, `astropy`, `reproject`, and `photutils`, we extracted and aligned calibrated Level 3 (`_coadd.asdf`) mosaics from the **Nancy Grace Roman Space Telescope** Wide Field Instrument (WFI) across three near-infrared filters (`F106` at `1.06 µm`, `F184` at `1.84 µm`, and `F213` at `2.13 µm`) centered on Pixel `#586797`.

Combining inverse-variance `F184 + F213` source detection, forced Kron AB-magnitude photometry, **ESA Gaia DR3** astrometric cross-matching, and **NASA/IPAC IRSA** archival checks (`Spitzer/GLIMPSE` and `AllWISE`) yielded three primary findings:
1. **Confirmed Cluster Membership at ~8,600–9,000 Light-Years:** Three bright stars in the field share tightly clustered Gaia DR3 parallaxes (`0.362–0.378 mas`), confirming physical membership in the Gum 31 star-forming complex.
2. **80% Gaia-Unseen Infrared Detections Among Reddest Sources:** Eight of the ten reddest sources (`F106 − F213 > +2.1` mag or complete `F106` dropouts) lack any optical counterpart in Gaia DR3 (`G > 21` mag).
3. **Sub-Spitzer / Sub-WISE Sensitivity:** All eight Gaia-unseen candidates (`F213 = 22.83–24.77` AB mag) fall below the detection limits of `Spitzer/GLIMPSE` and `AllWISE`, clustering inside a dark foreground dust cavity crossing the center of the cutout.

---

## 2. Pipeline Architecture & Methodology

* **Sky-Cell Footprint Isolation:** Filtered MAST observation polygons (`s_region`) to isolate the exact Level 3 sky cell (`160m57x30y41`) covering `RA = 158.7438°, Dec = -58.6254°` across `F106`, `F184`, and `F213`.
* **Nebular Background Subtraction & Detection:** Modeled Carina's diffuse ionized gas glow with `photutils.background.Background2D` and detected sources on a combined `F184 + F213` stack.
* **AB-Magnitude Photometry:** Converted Roman surface brightness (`MJy/sr`) to flux density (`Jy`) using the WFI pixel solid angle (`sr/px`) to compute `m_AB = -2.5 log10(F_Jy) + 8.90`.
* **Morphological & Extinction Classification:** Separated bright diffraction-spike foreground stars (`F213 < 20.5` mag, `ellipticity < 0.45`) from extended sources (`FWHM > 2.4` px) and flagged heavily reddened objects (`F106 − F213 ≥ 1.5` mag or `F106` dropouts) as dust-embedded candidates.

---

## 3. Kinematic & Distance Confirmation (ESA Gaia DR3)

Cross-matching the brightest Roman detections against **ESA Gaia DR3** reveals a coherent stellar population at the distance of Gum 31, alongside a luminous optically hidden star (`ID #23`):

| Roman ID | RA (J2000) | Dec (J2000) | `F213` (AB mag) | Gaia DR3 Source ID | Gaia `G` (mag) | Parallax (`mas`) | Est. Distance (`ly`) | Interpretation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **#64** | `158.738701` | `-58.622509` | `15.70` | `5351413325358879232` | `19.70` | `0.082` | `~39,870` | Distant background / halo star |
| **#55** | `158.741927` | `-58.624087` | `16.50` | `5351413256639399552` | `19.81` | `0.362` | `~9,012` | **Gum 31 cluster member** |
| **#32** | `158.747078` | `-58.626569` | `17.17` | `5351413256661625344` | `17.28` | `0.247` | `~13,180` | Background Galactic disk star |
| **#23** | `158.741112` | `-58.628320` | `17.42` | *No Gaia DR3 match* | `> 21.0` | — | — | **Heavily dust-extincted star (`A_V > 3.5` mag)** |
| **#39** | `158.742398` | `-58.625701` | `18.75` | `5351413256639398272` | `19.90` | `0.378` | `~8,628` | **Gum 31 cluster member** |
| **#12** | `158.738579` | `-58.625702` | `19.58` | `5351411779170645760` | `19.25` | `0.370` | `~8,812` | **Gum 31 cluster member** |

---

## 4. Catalog of 8 Gaia-, Spitzer-, & WISE-Unseen Infrared Sources

Using a tight `1.5"` cone search against **ESA Gaia DR3** and a `3.0"` cone search against **NASA/IPAC IRSA** (`Spitzer/GLIMPSE` and `AllWISE`), the following eight extreme-red / `F106`-dropout sources show zero prior optical or mid-infrared counterparts:

| Roman ID | RA (J2000) | Dec (J2000) | `F106` (`1.06 µm`) | `F184` (`1.84 µm`) | `F213` (`2.13 µm`) | `F106 − F213` | `FWHM` (`px`) | Gaia / Spitzer / WISE | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **#40** | `158.743132` | `-58.625374` | `DROP` | `23.43` | `22.83` | `DROP` | `5.57` | Unseen in all | Brightest `F106` dropout; central dust lane |
| **#36** | `158.744062` | `-58.626572` | `DROP` | `24.76` | `24.42` | `DROP` | `2.47` | Unseen in all | `F106` dropout in tight southern mini-group |
| **#48** | `158.748671` | `-58.625367` | `28.49` | `23.64` | `24.01` | `+4.48` | `4.21` | Unseen in all | Extreme red excess (`+4.48` mag); eastern ridge |
| **#11** | `158.744654` | `-58.626661` | `27.70` | `25.12` | `24.51` | `+3.18` | `2.51` | Unseen in all | Member of tight `#36/#37/#11` group (`~5,300 AU`) |
| **#15** | `158.740706` | `-58.624824` | `26.87` | `23.06` | `24.02` | `+2.86` | `1.95` | Unseen in all | Compact infrared source near NW ridge |
| **#13** | `158.743789` | `-58.625710` | `26.99` | `24.41` | `24.46` | `+2.53` | `2.56` | Unseen in all | Embedded inside central dark dust pocket |
| **#04** | `158.744311` | `-58.628110` | `27.04` | `24.13` | `24.77` | `+2.27` | `2.10` | Unseen in all | Isolated `embedded_protostar` candidate (South) |
| **#37** | `158.743793` | `-58.626473` | `25.97` | `23.82` | `23.79` | `+2.17` | `4.54` | Unseen in all | Extended component of `#36/#37/#11` group |

---

## 5. Data Acknowledgments

* **Space Telescope Data:** Retrieved from the Mikulski Archive for Space Telescopes (MAST) at the Space Telescope Science Institute (STScI).
* **Archival Catalogs:** Cross-matched using the European Space Agency (ESA) Gaia DR3 archive and the NASA/IPAC Infrared Science Archive (IRSA).
