# ESS-PY-01: Coordinate Transformations, Data Models, and Memory-Safe Slicing in Infrared Protostar Photometry

**Curriculum Track:** Python for Observational Astrophysics (`PY-01` – `PY-05`)  
**Primary Codebase:** `F:\rdl\roman_pixel_pipeline2.py` (Lines 26–295, 352–359)  
**Astrophysical Target:** Gum 31 / Carina Nebula Star-Forming Complex ($\mathrm{RA} = 158.7438^\circ$, $\mathrm{Dec} = -58.6254^\circ$)  

---

## 1. Introduction: The Observational Challenge of Embedded Star Formation
Young Stellar Objects (YSOs) and Class I/II protostars form inside dense molecular clouds where optical light is heavily extinguished by interstellar dust. To penetrate the dust lanes of **Gum 31** ($\sim 2.5\,\mathrm{kpc}$ distant in the Carina Complex), wide-field near-infrared surveys such as the Nancy Grace Roman Space Telescope rely on multi-band imaging across `F106` ($1.06\,\mu\mathrm{m}$), `F184` ($1.84\,\mu\mathrm{m}$), and `F213` ($2.13\,\mu\mathrm{m}$). Extracting reliable color indices ($F106 - F213$) to measure dust reddening and circumstellar disk excess requires sub-pixel astrometric alignment across large focal-plane arrays without exhausting workstation memory.

---

## 2. Methodological Trade-Off: Classical FITS Linear WCS vs. Roman ASDF + `gwcs`
Classical astronomical pipelines store image arrays and World Coordinate System (WCS) metadata in Flexible Image Transport System (FITS) headers using linear affine transformations (`CD1_1`, `CD1_2`, `CD2_1`, `CD2_2`) paired with polynomial Simple Imaging Polynomial (`SIP`) distortion corrections. While effective for narrow fields, linear FITS headers struggle to represent the complex, non-linear optical distortions across wide-field infrared focal planes.

In `roman_pixel_pipeline2.py` (Lines 216–243), the pipeline adopts the Advanced Scientific Data Format (`ASDF`) via `roman_datamodels.open()` (`rdm.open`):
1. **Hierarchical Metadata Integrity (`PY-02`, Lines 216–228):** Instead of parsing 80-character FITS header cards, `get_roman_mjysr_conversion()` accesses typed attributes directly from `dm.meta.photometry` (`pixelarea_steradians` and `conversion_megajanskys`), preventing unit-conversion drift when computing Pogson AB magnitudes.
2. **Non-Linear Sky-to-Pixel Inversion (`PY-04`, Lines 234–243):** Rather than approximating detector geometry with a flat tangent plane prematurely, `dm.meta.wcs.world_to_pixel_values(ra_deg, dec_deg)` evaluates Roman's Generalized WCS (`gwcs`) pipeline to locate Gum 31's exact detector coordinates `(x_cen, y_cen)` before projecting onto a standardized `0.11"/px` `RA---TAN` output grid (`build_tan_wcs`, Lines 286–295).

---

## 3. Memory-Safe Sub-Array Slicing and Spherical Sky Queries
Processing full-frame Level 3 coadded mosaics (`_coadd.asdf`) in double-precision floating point (`float64`) creates severe RAM bottlenecks during multi-band parameter sweeps (`--size 100`, `150`, `200`). `roman_pixel_pipeline2.py` resolves this through three architectural safeguards:
* **Spherical Footprint Pre-Filtering (`PY-03`, Lines 133–176):** Before downloading or opening large mosaics, `point_in_s_region()` parses MAST STC-S `POLYGON` boundaries into a `matplotlib.path.Path` object and ranks candidate tiles using $\cos(\delta)$-corrected angular separations at $\delta \approx -58.6^\circ$.
* **Context-Managed `float32` Extraction (`PY-02` & `PY-05`, Lines 232–253):** Opening files inside a `with rdm.open(local_file) as dm:` context manager guarantees immediate file-handle release, while casting `dm.data` to `np.float32` cuts array memory footprint by 50% without sacrificing photometric precision relative to background sky noise.
* **Boundary-Clamped `NaN` Padding (`PY-05`, Lines 245–253):** If a target coordinate lies near the edge of a mosaic tile, standard NumPy slicing risks raising an `IndexError` or returning truncated dimensions. `slice_local_roman_asdf()` clamps slice bounds (`max(0, y_cen - half)` to `min(ny, y_cen + half)`) and embeds valid pixels into a `NaN`-initialized `(cutout_size, cutout_size)` buffer—preserving array shape for downstream flux-conserving reprojection (`reproject_adaptive`).

---

## 4. Conclusion
By combining `ASDF` + `gwcs` non-linear astrometry with boundary-safe `float32` sub-array slicing, `roman_pixel_pipeline2.py` transforms multi-gigabyte survey products into calibrated, sub-arcsecond cutouts. This computational precision directly enables the astrophysical goal of isolating deeply embedded protostars in Gum 31 via their $F106 - F213$ reddening and mid-infrared excess.
