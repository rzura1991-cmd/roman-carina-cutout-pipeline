# Roman Space Telescope Master Book & Reference Manual
**Multi-Observatory Near-Infrared Cutout, Alignment, Photometry & Archival Cross-Match Pipeline**  
**Target:** Carina Nebula / Gum 31 (`NGC 3324`) — Pixel `#586797` (`RA = 158.7438°`, `Dec = -58.6254°`, `200 × 200` px)

---

## Table of Contents
1. [Chapter 1: System Architecture & 8 GB RAM / SSD Optimization](#chapter-1-system-architecture--8-gb-ram--ssd-optimization)
2. [Chapter 2: MAST Level 3 `_coadd.asdf` Sky-Cell Slicing (`dm.meta.wcs`)](#chapter-2-mast-level-3-_coaddasdf-sky-cell-slicing-dmmetawcs)
3. [Chapter 3: Nebular Background Subtraction & Source Detection (`detect_snr_threshold = 2.6`)](#chapter-3-nebular-background-subtraction--source-detection-detect_snr_threshold--26)
4. [Chapter 4: Diffraction-Spike Star vs. Galaxy Classifier Refinement](#chapter-4-diffraction-spike-star-vs-galaxy-classifier-refinement)
5. [Chapter 5: Multi-Archive Cross-Matching (ESA Gaia DR3 & NASA/IPAC IRSA)](#chapter-5-multi-archive-cross-matching-esa-gaia-dr3--nasaipac-irsa)
6. [Chapter 6: Publication Finder Charts, Repository Hygiene & Open-Science Workflow](#chapter-6-publication-finder-charts-repository-hygiene--open-science-workflow)
7. [Chapter 7: Full Runnable Reference Script (`roman_pixel_pipeline2.py`)](#chapter-7-full-runnable-reference-script-roman_pixel_pipeline2py)
8. [Chapter 8 (Appendix): Archival Cross-Match & Finder Chart Scripts (`crossmatch.py` & `finder_and_ir_check.py`)](#chapter-8-appendix-archival-cross-match--finder-chart-scripts-crossmatchpy--finder_and_ir_checkpy)

---

## Chapter 1: System Architecture & 8 GB RAM / SSD Optimization
* **Storage Hierarchy:** Active virtual environments (`roman-env`) and cached Level 3 `.asdf` tiles (`248–503 MB` per band) belong on an internal NVMe/SATA SSD (`C:\rdl\`) rather than an external spinning USB hard drive (`F:\`), cutting Python import and array I/O latency by 5–10×.
* **Memory Footprint Management (`8 GB` RAM):** Each unpacked `4,500 × 4,500` float32 mosaic occupies ~300–500 MB in memory. Deleting the full array (`del data`) and invoking `gc.collect()` immediately inside `slice_local_roman_asdf()` keeps peak RAM usage well under 1 GB.
* **Antivirus Exclusions:** Excluding `roman-env` from real-time file scanning prevents stalls when unpacking `s3fs` and `roman_datamodels` JSON schema trees.

---

## Chapter 2: MAST Level 3 `_coadd.asdf` Sky-Cell Slicing (`dm.meta.wcs`)
* **Sky-Cell Footprint Verification:** Querying MAST (`obs_collection="ROMAN"`, `calib_level=[3]`) returns overlapping sky-cell tiles (e.g., `160m57x30y41`). Evaluating `dm.meta.wcs.world_to_pixel(target)` confirms that `(x_px, y_px)` falls strictly inside `[0, nx) × [0, ny)` before slicing.
* **Flux-Conserving Reprojection:** `F106` (`1.06 µm`) and `F184` (`1.84 µm`) cutouts are resampled onto the `F213` (`2.13 µm`, `0.11"/px`) reference TAN WCS grid via `reproject_adaptive(..., conserve_flux=True)`.
* **AB Magnitude Conversion:** Integrated Kron flux sums in `MJy/sr` are multiplied by `1e6 * pixelarea_steradians` to yield flux density `F_Jy`, then converted via `m_AB = -2.5 * log10(F_Jy) + 8.90`.

---

## Chapter 3: Nebular Background Subtraction & Source Detection (`detect_snr_threshold = 2.6`)
* **2D Background Modeling:** `Background2D` (`box_size=(32, 32)`, `MedianBackground`) removes Carina's diffuse ionized gas emission prior to photometry.
* **Inverse-Variance Stack:** Combining `F184` and `F213` weighted by `1 / rms^2` maximizes sensitivity to dust-reddened sources.
* **Nebular Ripple Rejection:** Raising `detect_snr_threshold` from `1.6` to `2.6` and `detect_npixels` from `6` to `8` eliminates false green detections along wispy nebular filaments.

---

## Chapter 4: Diffraction-Spike Star vs. Galaxy Classifier Refinement
* **Bright Star Override (`is_bright_star`):** Bright foreground stars (`F213 < 20.5` mag, `ellipticity < 0.45`) exhibit 6-pointed WFI diffraction spikes that inflate `FWHM > 2.4 px`. Overriding `is_extended` keeps `ID #64` (`15.70` mag), `ID #55` (`16.50` mag), and `ID #32` (`17.17` mag) classified as `point_star`.
* **Coherent Galaxy Criteria (`is_coherent_galaxy`):** Faint extended sources require `fwhm_px > 2.4`, `ellipticity < 0.65`, and `F213 < 25.2` mag.
* **Dust Extinction Flagging:** Sources with `F106 − F213 >= 1.5` mag or complete `F106` dropouts are tagged as `embedded_protostar` (compact) or `red_ir_galaxy` (extended).

---

## Chapter 5: Multi-Archive Cross-Matching (ESA Gaia DR3 & NASA/IPAC IRSA)
* **Gum 31 Cluster Distance Confirmation:** Gaia DR3 parallaxes for `ID #55` (`0.362 mas`, `~9,012 ly`), `ID #39` (`0.378 mas`, `~8,628 ly`), and `ID #12` (`0.370 mas`, `~8,812 ly`) confirm physical membership in Gum 31 (`NGC 3324`), whereas `ID #23` (`F213 = 17.42` mag) has no Gaia optical counterpart (`A_V > 3.5` mag).
* **8 Gaia-, Spitzer-, & WISE-Unseen Infrared Sources:** Tight `1.5"` Gaia DR3 and `3.0"` NASA/IPAC IRSA (`Spitzer/GLIMPSE`, `AllWISE`) cone searches confirm that `ID #40, #36, #48, #11, #15, #13, #04, #37` (`F213 = 22.83–24.77` mag) lie below prior optical and mid-IR survey limits.

---

## Chapter 6: Publication Finder Charts, Repository Hygiene & Open-Science Workflow
* **Custom Leader-Line Offsets:** Per-ID `(dx, dy)` pixel offsets separate crowded mini-cluster members (`ID #37` above, `ID #36` right with leader line, `ID #11` below-left with leader line) on the `F213` WCS finder chart.
* **Portable Path Hygiene & Git Privacy:** All hardcoded drive paths are replaced with `Path(__file__).resolve().parent`, `.gitignore` blocks `roman-env/` and `*.asdf`, and commits use `@users.noreply.github.com`.

---

## Chapter 7: Full Runnable Reference Script (`roman_pixel_pipeline2.py`)

```python
#!/usr/bin/env python3
"""
roman_pixel_pipeline2.py
Multi-Band Infrared Cutout, Alignment & Forced AB Photometry Pipeline
Target: Carina Nebula / Gum 31 (Pixel #586797: RA=158.7438 deg, Dec=-58.6254 deg)
"""
import gc
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import astropy.units as u
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
from astropy.stats import sigma_clipped_stats
from astropy.visualization import ZScaleInterval, ImageNormalize, AsinhStretch
from astroquery.mast import Observations
from photutils.background import Background2D, MedianBackground
from photutils.segmentation import SourceFinder, SourceCatalog
from reproject import reproject_adaptive
import roman_datamodels as rdm

warnings.filterwarnings("ignore")

BASE_DIR = Path(__file__).resolve().parent

CONFIG = {
    "pixel_id": 586797,
    "ra_deg": 158.7438,
    "dec_deg": -58.6254,
    "search_radius_deg": 0.5,
    "cutout_size_px": 200,
    "filters": ["F106", "F184", "F213"],
    "ref_filter": "F213",
    "detect_snr_threshold": 2.6,
    "detect_npixels": 8,
    "deblend_nlevels": 32,
    "deblend_contrast": 0.005,
    "output_dir": BASE_DIR / "roman_pixel_586797_outputs",
    "download_dir": BASE_DIR / "mast_downloads",
}


def query_roman_l3_tiles(ra_deg: float, dec_deg: float, radius_deg: float, filters: list[str], download_dir: Path) -> dict[str, Path]:
    """Query MAST for calibrated Level 3 Roman WFI _coadd.asdf mosaics covering target RA/Dec."""
    download_dir.mkdir(parents=True, exist_ok=True)
    target = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg)
    obs = Observations.query_criteria(
        obs_collection="ROMAN",
        calib_level=[3],
        filters=filters,
        coordinates=target,
        radius=radius_deg * u.deg,
    )
    local_files = {}
    for flt in filters:
        sub_obs = obs[obs["filters"] == flt]
        if len(sub_obs) == 0:
            raise RuntimeError(f"No Level 3 MAST observations found for {flt}")
        products = Observations.get_product_list(sub_obs)
        coadds = products[[str(fn).endswith("_coadd.asdf") for fn in products["productFilename"]]]
        for row in coadds:
            manifest = Observations.download_products(row, download_dir=str(download_dir), cache=True)
            fpath = Path(manifest["Local Path"][0])
            with rdm.open(fpath) as dm:
                ny, nx = dm.data.shape
                x_px, y_px = dm.meta.wcs.world_to_pixel(target)
                if 0 <= x_px < nx and 0 <= y_px < ny:
                    local_files[flt] = fpath
                    break
        if flt not in local_files:
            raise RuntimeError(f"Target coordinates fell outside all downloaded {flt} sky-cell tiles.")
    return local_files


def slice_local_roman_asdf(asdf_path: Path, ra_deg: float, dec_deg: float, size_px: int) -> dict:
    """Slice a cutout using dm.meta.wcs and immediately free the full mosaic array for 8 GB RAM safety."""
    target = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg)
    with rdm.open(asdf_path) as dm:
        data = np.array(dm.data, dtype=np.float32)
        gwcs_obj = dm.meta.wcs
        xc, yc = gwcs_obj.world_to_pixel(target)
        xc, yc = int(round(float(xc))), int(round(float(yc)))
        half = size_px // 2
        y0, y1 = max(0, yc - half), min(data.shape[0], yc + half)
        x0, x1 = max(0, xc - half), min(data.shape[1], xc + half)

        cutout = data[y0:y1, x0:x1].copy()
        pixel_area_sr = float(getattr(dm.meta.photometry, "pixelarea_steradians", 2.84e-13))

        # Build FITS TAN WCS approximation centered on the sliced cutout
        sky_center = gwcs_obj.pixel_to_world(x0 + cutout.shape[1] / 2.0, y0 + cutout.shape[0] / 2.0)
        sky_dx = gwcs_obj.pixel_to_world(x0 + cutout.shape[1] / 2.0 + 1.0, y0 + cutout.shape[0] / 2.0)
        sky_dy = gwcs_obj.pixel_to_world(x0 + cutout.shape[1] / 2.0, y0 + cutout.shape[0] / 2.0 + 1.0)

        w = WCS(naxis=2)
        w.wcs.crpix = [cutout.shape[1] / 2.0 + 0.5, cutout.shape[0] / 2.0 + 0.5]
        w.wcs.crval = [sky_center.ra.deg, sky_center.dec.deg]
        w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
        w.wcs.cunit = ["deg", "deg"]
        w.wcs.cd = np.array([
            [(sky_dx.ra.deg - sky_center.ra.deg) * np.cos(np.deg2rad(sky_center.dec.deg)),
             (sky_dy.ra.deg - sky_center.ra.deg) * np.cos(np.deg2rad(sky_center.dec.deg))],
            [sky_dx.dec.deg - sky_center.dec.deg,
             sky_dy.dec.deg - sky_center.dec.deg],
        ])

    del data
    gc.collect()
    return {"data": cutout, "wcs": w, "pixel_area_sr": pixel_area_sr}


def align_and_subtract_bg(cutouts: dict, ref_filter: str) -> dict:
    """Reproject all filters onto the reference WCS grid and subtract 2D nebular background."""
    ref_wcs = cutouts[ref_filter]["wcs"]
    ref_shape = cutouts[ref_filter]["data"].shape
    aligned = {}
    for flt, item in cutouts.items():
        if flt == ref_filter:
            reproj = item["data"].copy()
        else:
            reproj, _ = reproject_adaptive(
                (item["data"], item["wcs"]),
                ref_wcs,
                shape_out=ref_shape,
                conserve_flux=True,
            )
        bkg = Background2D(
            np.nan_to_num(reproj, nan=0.0),
            box_size=(32, 32),
            filter_size=(3, 3),
            bkg_estimator=MedianBackground(),
        )
        sub = reproj - bkg.background
        _, _, std = sigma_clipped_stats(sub, sigma=3.0)
        aligned[flt] = {
            "raw": reproj,
            "sub": sub,
            "rms": float(std),
            "wcs": ref_wcs,
            "pixel_area_sr": item["pixel_area_sr"],
        }
    return aligned


def mjysr_to_ab_mag(flux_mjysr_sum: float, pixel_area_sr: float) -> float:
    """Convert integrated MJy/sr pixel sum to AB magnitude."""
    if not np.isfinite(flux_mjysr_sum) or flux_mjysr_sum <= 0:
        return np.nan
    flux_jy = flux_mjysr_sum * 1e6 * pixel_area_sr
    return float(-2.5 * np.log10(flux_jy) + 8.90)


def detect_and_measure_sources(aligned: dict, cfg: dict) -> pd.DataFrame:
    """Detect on inverse-variance F184 + F213 stack, extract forced AB photometry, and classify."""
    ref = aligned[cfg["ref_filter"]]
    w184 = 1.0 / max(aligned["F184"]["rms"] ** 2, 1e-12)
    w213 = 1.0 / max(aligned["F213"]["rms"] ** 2, 1e-12)
    det_img = (w184 * aligned["F184"]["sub"] + w213 * aligned["F213"]["sub"]) / (w184 + w213)
    det_rms = np.sqrt(1.0 / (w184 + w213))

    finder = SourceFinder(
        npixels=cfg["detect_npixels"],
        deblend=True,
        nlevels=cfg["deblend_nlevels"],
        contrast=cfg["deblend_contrast"],
        progress_bar=False,
    )
    segm = finder(det_img, cfg["detect_snr_threshold"] * det_rms)
    if segm is None:
        return pd.DataFrame()

    ref_cat = SourceCatalog(ref["sub"], segm, wcs=ref["wcs"])
    band_mags = {}
    for flt in cfg["filters"]:
        cat_f = SourceCatalog(aligned[flt]["sub"], segm, wcs=ref["wcs"])
        band_mags[flt] = [
            mjysr_to_ab_mag(float(fsum), aligned[flt]["pixel_area_sr"])
            for fsum in cat_f.kron_flux
        ]

    rows = []
    for idx, src in enumerate(ref_cat):
        sky = ref["wcs"].pixel_to_world(src.xcentroid, src.ycentroid)
        m106 = band_mags["F106"][idx]
        m184 = band_mags["F184"][idx]
        m213 = band_mags["F213"][idx]
        fwhm_px = float(src.fwhm.value) if hasattr(src.fwhm, "value") else float(src.fwhm)
        ellip = float(src.ellipticity.value) if hasattr(src.ellipticity, "value") else float(src.ellipticity)

        is_bright_star = np.isfinite(m213) and (m213 < 20.5) and (ellip < 0.45)
        is_coherent_galaxy = (
            (not is_bright_star)
            and (fwhm_px > 2.4)
            and (ellip < 0.65)
            and (np.isfinite(m213) and m213 < 25.2)
        )
        is_f106_dropout = (not np.isfinite(m106)) and np.isfinite(m213)
        is_heavily_reddened = np.isfinite(m106) and np.isfinite(m213) and ((m106 - m213) >= 1.5)

        if (is_f106_dropout or is_heavily_reddened) and not is_coherent_galaxy:
            cls = "embedded_protostar"
        elif (is_f106_dropout or is_heavily_reddened) and is_coherent_galaxy:
            cls = "red_ir_galaxy"
        elif is_coherent_galaxy:
            cls = "candidate_galaxy"
        else:
            cls = "point_star"

        rows.append({
            "id": int(src.label),
            "x_px": float(src.xcentroid),
            "y_px": float(src.ycentroid),
            "ra_deg": float(sky.ra.deg),
            "dec_deg": float(sky.dec.deg),
            "fwhm_px": fwhm_px,
            "ellipticity": ellip,
            "f106_ab_mag": m106,
            "f184_ab_mag": m184,
            "f213_ab_mag": m213,
            "color_f106_f213": (m106 - m213) if (np.isfinite(m106) and np.isfinite(m213)) else np.nan,
            "classification": cls,
        })
    return pd.DataFrame(rows)


def export_outputs(aligned: dict, df: pd.DataFrame, cfg: dict) -> None:
    """Export FITS cube, CSV source catalog, DS9 .reg overlay, and 4-panel composite PNG."""
    out = cfg["output_dir"]
    out.mkdir(parents=True, exist_ok=True)
    pid = cfg["pixel_id"]
    ref_wcs = aligned[cfg["ref_filter"]]["wcs"]

    # 1. Multi-extension aligned FITS cube
    hdul = fits.HDUList([fits.PrimaryHDU(header=ref_wcs.to_header())])
    for flt in cfg["filters"]:
        hdr = ref_wcs.to_header()
        hdr["FILTER"] = flt
        hdr["BUNIT"] = "MJy/sr"
        hdul.append(fits.ImageHDU(data=aligned[flt]["sub"].astype(np.float32), header=hdr, name=flt))
    hdul.writeto(out / f"pixel_{pid}_multi_obs_aligned.fits", overwrite=True)

    # 2. CSV catalog
    df.to_csv(out / f"pixel_{pid}_source_catalog.csv", index=False)

    # 3. SAOImageDS9 FK5 region file
    color_map = {
        "point_star": "cyan",
        "candidate_galaxy": "green",
        "embedded_protostar": "magenta",
        "red_ir_galaxy": "yellow",
    }
    reg_lines = [
        "# Region file format: DS9 version 4.1",
        'global color=cyan dashlist=8 3 width=1 font="helvetica 9 normal roman" select=1',
        "fk5",
    ]
    for _, r in df.iterrows():
        c = color_map.get(r["classification"], "white")
        reg_lines.append(
            f'circle({r["ra_deg"]:.7f},{r["dec_deg"]:.7f},0.45") # color={c} text={{#{int(r["id"])}}}'
        )
    (out / f"pixel_{pid}_sources.reg").write_text("
".join(reg_lines), encoding="utf-8")

    # 4. 4-panel diagnostic PNG
    fig, axes = plt.subplots(2, 2, figsize=(11, 10), dpi=300)
    panels = [
        (axes[0, 0], aligned["F106"]["sub"], "Roman F106 (1.06 um) — High Dust Extinction", "cividis"),
        (axes[0, 1], aligned["F213"]["sub"], "Roman F213 (2.13 um) — Dust-Penetrating Near-IR", "magma"),
        (axes[1, 0], aligned["F213"]["sub"], "Classified Detections (Cyan=Star, Green=Gal, Mag=YSO)", "gray"),
    ]
    for ax, img, title, cmap in panels:
        clean = np.nan_to_num(img, nan=0.0)
        vmin, vmax = ZScaleInterval(contrast=0.22).get_limits(clean)
        norm = ImageNormalize(vmin=vmin, vmax=vmax, stretch=AsinhStretch(a=0.08))
        ax.imshow(clean, origin="lower", cmap=cmap, norm=norm)
        ax.set_title(title, fontsize=9.5, fontweight="bold")
        ax.set_xlabel("X (px)")
        ax.set_ylabel("Y (px)")

    for _, r in df.iterrows():
        circ = plt.Circle((r["x_px"], r["y_px"]), radius=5.0, edgecolor=color_map.get(r["classification"], "white"), facecolor="none", lw=1.2)
        axes[1, 0].add_patch(circ)

    # False-color RGB (R=F213, G=F184, B=F106)
    rgb = np.zeros((*aligned["F213"]["sub"].shape, 3), dtype=np.float32)
    for ch, flt in enumerate(["F213", "F184", "F106"]):
        arr = np.nan_to_num(aligned[flt]["sub"], nan=0.0)
        lo, hi = np.percentile(arr, [2, 99.3])
        rgb[..., ch] = np.clip((arr - lo) / max(hi - lo, 1e-6), 0, 1) ** 0.65
    axes[1, 1].imshow(rgb, origin="lower")
    axes[1, 1].set_title("Multi-Band RGB Composite (R=F213, G=F184, B=F106)", fontsize=9.5, fontweight="bold")
    axes[1, 1].set_xlabel("X (px)")
    axes[1, 1].set_ylabel("Y (px)")

    plt.tight_layout()
    plt.savefig(out / f"pixel_{pid}_multi_obs_composite.png", dpi=300)
    plt.close(fig)


def main():
    local_tiles = query_roman_l3_tiles(
        CONFIG["ra_deg"], CONFIG["dec_deg"], CONFIG["search_radius_deg"], CONFIG["filters"], CONFIG["download_dir"]
    )
    cutouts = {
        flt: slice_local_roman_asdf(path, CONFIG["ra_deg"], CONFIG["dec_deg"], CONFIG["cutout_size_px"])
        for flt, path in local_tiles.items()
    }
    aligned = align_and_subtract_bg(cutouts, CONFIG["ref_filter"])
    catalog_df = detect_and_measure_sources(aligned, CONFIG)
    export_outputs(aligned, catalog_df, CONFIG)
    print(f"Completed Pixel #{CONFIG['pixel_id']}: {len(catalog_df)} sources cataloged.")
    if len(catalog_df) > 0:
        print(catalog_df["classification"].value_counts().to_string())


if __name__ == "__main__":
    main()

```

---

## Chapter 8 (Appendix): Archival Cross-Match & Finder Chart Scripts (`crossmatch.py` & `finder_and_ir_check.py`)

### 8.1 ESA Gaia DR3 Reddest / `F106`-Dropout Cross-Match (`crossmatch.py`)

```python
#!/usr/bin/env python3
"""
crossmatch.py
Cross-match the 10 reddest / F106-dropout Roman WFI detections against ESA Gaia DR3
using a 1.5 arcsec cone search to identify optically invisible infrared sources.
"""
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.gaia import Gaia

warnings.filterwarnings("ignore")
Gaia.MAIN_GAIA_TABLE = "gaiadr3.gaia_source"

BASE_DIR = Path(__file__).resolve().parent
CATALOG_PATH = BASE_DIR / "roman_pixel_586797_outputs" / "pixel_586797_source_catalog.csv"

df = pd.read_csv(CATALOG_PATH)
df["color_f106_f213"] = df["f106_ab_mag"] - df["f213_ab_mag"]

# Prioritize F106 dropouts first, then the reddest measured (F106 - F213) sources
dropouts = df[df["f106_ab_mag"].isna() & df["f213_ab_mag"].notna()].sort_values("f213_ab_mag")
reddest = df.dropna(subset=["color_f106_f213"]).sort_values("color_f106_f213", ascending=False)
targets = pd.concat([dropouts, reddest], ignore_index=True).head(10)

print('\n=== ESA GAIA DR3 CROSS-MATCH (1.5" RADIUS — 10 REDDEST / F106 DROPOUTS) ===')
no_gaia_count = 0

for _, r in targets.iterrows():
    coord = SkyCoord(ra=r.ra_deg * u.deg, dec=r.dec_deg * u.deg)
    c_str = f"{r.color_f106_f213:+.2f}" if np.isfinite(r.color_f106_f213) else "DROP"
    try:
        j = Gaia.cone_search_async(coord, radius=1.5 * u.arcsec, verbose=False)
        res = j.get_results()
        if len(res) > 0:
            g0 = res.to_pandas().iloc[0]
            sep_arcsec = float(g0.get("dist", float("nan"))) * 3600.0
            plx = float(g0.get("parallax", float("nan")))
            dist_ly = (1000.0 / plx) * 3.26156 if plx > 0 else float("nan")
            gaia_txt = (
                f'MATCH (sep={sep_arcsec:.2f}") Gaia DR3 {g0.get("source_id")} | '
                f'G={g0.get("phot_g_mean_mag", float("nan")):.2f} | Plx={plx:.3f} mas (~{dist_ly:,.0f} ly)'
            )
        else:
            no_gaia_count += 1
            gaia_txt = "NO GAIA DR3 MATCH (dust-obscured or unseen in optical)"
    except Exception as exc:
        gaia_txt = f"Query error: {exc}"

    print(
        f"Roman ID #{int(r.id):02d} | F106={r.f106_ab_mag:.2f} | F213={r.f213_ab_mag:.2f} | "
        f"Color={c_str} | Class={r.classification}"
    )
    print(f"  RA={r.ra_deg:.6f}, Dec={r.dec_deg:.6f} -> {gaia_txt}")

print(f"\nSummary: {no_gaia_count} of {len(targets)} reddest Roman sources are completely unseen in Gaia DR3.")

```

### 8.2 NASA/IPAC IRSA Mid-IR Check & Publication Finder Chart (`finder_and_ir_check.py`)

```python
#!/usr/bin/env python3
"""
finder_and_ir_check.py
Query NASA/IPAC IRSA (Spitzer/GLIMPSE & AllWISE) for the 8 Gaia-unseen infrared candidates
and render a publication-style WCS finder chart with non-overlapping label offsets.
"""
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import astropy.units as u
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
from astropy.visualization import ZScaleInterval, ImageNormalize, AsinhStretch
from astroquery.ipac.irsa import Irsa

warnings.filterwarnings("ignore")
Irsa.ROW_LIMIT = 5

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "roman_pixel_586797_outputs"
TARGET_IDS = [40, 36, 48, 11, 15, 13, 4, 37]

# 1. Load catalog & F213 cutout
df = pd.read_csv(OUT_DIR / "pixel_586797_source_catalog.csv")
df["color_f106_f213"] = df["f106_ab_mag"] - df["f213_ab_mag"]
sub = df[df["id"].isin(TARGET_IDS)].copy()
sub["order"] = sub["id"].apply(lambda x: TARGET_IDS.index(int(x)))
sub = sub.sort_values("order").drop(columns=["order"])

with fits.open(OUT_DIR / "pixel_586797_multi_obs_aligned.fits") as hdul:
    f213_ext = [h.name for h in hdul if "F213" in h.name.upper()][0]
    f213_data = hdul[f213_ext].data
    f213_wcs = WCS(hdul[f213_ext].header)

# 2. Query NASA/IPAC IRSA for Spitzer GLIMPSE & AllWISE mid-IR counterparts
print("\n=== SUMMARY TABLE & NASA/IPAC IRSA MID-IR CHECK (8 GAIA-UNSEEN CANDIDATES) ===")
rows_summary = []

for _, r in sub.iterrows():
    coord = SkyCoord(ra=r.ra_deg * u.deg, dec=r.dec_deg * u.deg)
    spitzer_str = "None"
    wise_str = "None"

    for cat in ("glimpse_s07", "glimpse3d_2007"):
        try:
            sp_tbl = Irsa.query_region(coord, catalog=cat, spatial="Cone", radius=3 * u.arcsec)
            if len(sp_tbl) > 0:
                sp0 = sp_tbl.to_pandas().iloc[0]
                i1 = sp0.get("mag3_6", np.nan)
                i2 = sp0.get("mag4_5", np.nan)
                spitzer_str = f"Match ([3.6]={i1:.2f}, [4.5]={i2:.2f})"
                break
        except Exception:
            continue

    try:
        w_tbl = Irsa.query_region(coord, catalog="allwise_p3as_psd", spatial="Cone", radius=3 * u.arcsec)
        if len(w_tbl) > 0:
            w0 = w_tbl.to_pandas().iloc[0]
            w1 = w0.get("w1mpro", np.nan)
            w2 = w0.get("w2mpro", np.nan)
            wise_str = f"Match (W1={w1:.2f}, W2={w2:.2f})"
    except Exception:
        pass

    c_txt = f"{r.color_f106_f213:+.2f}" if np.isfinite(r.color_f106_f213) else "DROP"
    rows_summary.append({
        "ID": f"#{int(r.id):02d}",
        "RA (deg)": f"{r.ra_deg:.6f}",
        "Dec (deg)": f"{r.dec_deg:.6f}",
        "F106": f"{r.f106_ab_mag:.2f}" if np.isfinite(r.f106_ab_mag) else "DROP",
        "F184": f"{r.f184_ab_mag:.2f}" if np.isfinite(r.f184_ab_mag) else "N/A",
        "F213": f"{r.f213_ab_mag:.2f}",
        "F106-F213": c_txt,
        "FWHM(px)": f"{r.fwhm_px:.2f}",
        "Spitzer/GLIMPSE": spitzer_str,
        "AllWISE": wise_str,
    })

summary_df = pd.DataFrame(rows_summary)
print(summary_df.to_string(index=False))
summary_df.to_csv(OUT_DIR / "pixel_586797_gaia_unseen_summary.csv", index=False)

# 3. Generate Publication-Style Finder Chart with Non-Overlapping Label Offsets
fig = plt.figure(figsize=(8.5, 8.0), dpi=300)
ax = fig.add_subplot(111, projection=f213_wcs)

vmin, vmax = ZScaleInterval(contrast=0.22).get_limits(np.nan_to_num(f213_data, nan=np.nanmedian(f213_data)))
norm = ImageNormalize(vmin=vmin, vmax=vmax, stretch=AsinhStretch(a=0.08))
im = ax.imshow(f213_data, origin="lower", cmap="magma", norm=norm)

label_offsets = {
    40: (0.0, 10.5),
    13: (0.0, 10.5),
    15: (0.0, 10.5),
    48: (0.0, 10.5),
    4:  (0.0, 10.5),
    37: (2.0, 12.0),     # Above tight mini-cluster
    36: (34.0, -3.0),    # Right of mini-cluster with leader line
    11: (-30.0, -14.5),  # Below-left of mini-cluster with leader line
}

for _, r in sub.iterrows():
    sid = int(r.id)
    x, y = float(r.x_px), float(r.y_px)
    is_drop = not np.isfinite(r.f106_ab_mag)
    color = "#00FFFF" if is_drop else "#39FF14"
    circ = plt.Circle((x, y), radius=6.2, edgecolor=color, facecolor="none", lw=1.6)
    ax.add_patch(circ)

    dx, dy = label_offsets.get(sid, (0.0, 10.0))
    ax.annotate(
        f"ID #{sid:02d} ({r.f213_ab_mag:.1f}m)",
        xy=(x, y),
        xytext=(x + dx, y + dy),
        color=color,
        fontsize=8.5,
        fontweight="bold",
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.18", facecolor="black", alpha=0.72, edgecolor="none"),
        arrowprops=dict(arrowstyle="-", color=color, lw=0.9, shrinkA=0, shrinkB=6.5) if abs(dx) > 10 else None,
    )

# Add 2.0 arcsec scalebar (~18.18 px at 0.11"/px)
scale_px = 2.0 / 0.11
ax.plot([14, 14 + scale_px], [14, 14], color="white", lw=2.5)
ax.text(14 + scale_px / 2.0, 20, '2.0" (~5,300 AU at Gum 31)', color="white", fontsize=8.5, fontweight="bold", ha="center")

legend_elems = [
    Line2D([0], [0], marker="o", color="w", label="F106 Dropout (Unseen at 1.06 um)", markerfacecolor="none", markeredgecolor="#00FFFF", markersize=9, lw=1.5),
    Line2D([0], [0], marker="o", color="w", label="Extreme Red (F106 - F213 > +2.1 mag)", markerfacecolor="none", markeredgecolor="#39FF14", markersize=9, lw=1.5),
]
ax.legend(handles=legend_elems, loc="upper left", facecolor="black", edgecolor="gray", labelcolor="white", fontsize=8.5)

ax.set_xlabel("Right Ascension (J2000)", fontsize=10, fontweight="bold")
ax.set_ylabel("Declination (J2000)", fontsize=10, fontweight="bold")
ax.set_title("Roman WFI F213 (2.13 um) Finder Chart — Gaia-Unseen Infrared Sources\nCarina Nebula / Gum 31 (Pixel #586797)", fontsize=11, fontweight="bold", pad=12)
ax.coords.grid(True, color="white", ls=":", alpha=0.35)

cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
cbar.set_label("Surface Brightness (MJy/sr)", fontsize=9)

finder_path = OUT_DIR / "pixel_586797_gaia_unseen_finder.png"
plt.tight_layout()
plt.savefig(finder_path, dpi=300)
plt.close(fig)
print(f"\nSaved publication finder chart to: {finder_path}")

```
