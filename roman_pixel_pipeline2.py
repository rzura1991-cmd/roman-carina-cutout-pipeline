#!/usr/bin/env python3
"""
Unified Multi-Filter Roman + Multi-Observatory (HST/JWST) Pixel Pipeline
Target: Carina Nebula / Gum 31 Complex — Pixel #586797 (Mosaic X=31396, Y=13917)

Capabilities:
  1. Queries MAST for Nancy Grace Roman Space Telescope L3/L2 ASDF images across
     multiple filters (F106, F184, F213) at the offset-corrected sky coordinates.
  2. Extracts a 200x200 cutout via ASDFCutout (or direct S3/download fallback) and
     aligns F106, F184, and F213 onto a common Roman WCS grid using reproject_adaptive.
  3. Automatically fetches overlapping Hubble (HST) and Webb (JWST) calibrated FITS
     images and reprojects them onto the exact same Roman pixel grid.
  4. Builds a deep inverse-variance weighted detection stack from F184 + F213 to
     uncover dust-embedded protostars and faint background galaxies.
  5. Performs forced AB-magnitude photometry across F106, F184, F213, HST, and JWST,
     computing dust-reddening color indices (F106 - F213) to flag deeply embedded stars
     that vanish at 1.06 um and blaze at 1.84-2.13 um.
  6. Exports:
       - Multi-extension aligned FITS cube (pixel_586797_multi_obs_aligned.fits)
       - Forced AB-magnitude & classification CSV (pixel_586797_source_catalog.csv)
       - Color-coded DS9 / Aladin FK5 region file (pixel_586797_sources.reg)
       - Multi-panel diagnostic & RGB visual composite (pixel_586797_multi_obs_composite.png)
"""

import json 
import math
import os
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse

from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.nddata import Cutout2D
from astropy.stats import SigmaClip
from astropy.visualization import make_lupton_rgb, simple_norm
from astropy.wcs import WCS
from astropy.visualization import simple_norm

from astroquery.mast import Observations, MastMissions
from photutils.background import Background2D, MedianBackground
from photutils.segmentation import SourceCatalog, deblend_sources, detect_sources
from photutils.utils import circular_footprint
from astropy.convolution import convolve, Gaussian2DKernel
from reproject import reproject_adaptive
import roman_datamodels as rdm
import argparse


warnings.filterwarnings("ignore", category=UserWarning)

# ==============================================================================
# 1. CONFIGURATION
# ==============================================================================
CONFIG = {
    "target_name": "Carina Nebula / Gum 31 — Pixel #586797",
    "pixel_id": 586797,
    "mosaic_xy": (31396, 13917),
    # Offset-corrected sky position for mosaic pixel (31396, 13917)
    "target_ra_deg": 158.7438,
    "target_dec_deg": -58.6254,
    "search_radius_deg": 0.5,
    "roman_pixel_scale_arcsec": 0.11,
    # Roman filters to retrieve & align (short-to-long IR for dust penetration)
    "roman_filters": ["F106", "F184", "F213"],
    "reference_filter": "F184",
    # Detection & deblending parameters (tuned for faint galaxies & embedded YSOs)
    "bkg_box_size": 24,
    "bkg_filter_size": 3,
    "detect_snr_threshold": 3.2,
    "detect_npixels": 9,
    "smooth_fwhm_px": 2.2,
    "deblend_nlevels": 32,
    "deblend_contrast": 0.002,
    # Classification thresholds
    "galaxy_fwhm_min_px": 2.25,
    "galaxy_ellipticity_min": 0.22,
    "embedded_f106_f213_color_min": 1.5,   # m_AB(F106) - m_AB(F213) >= 1.5 mag
    "embedded_f106_snr_max": 3.0,          # Or faint/undetected in F106 while bright in F213
    "ir_excess_roman_jwst_min": 0.8,
    "optical_dropout_hst_roman_min": 1.2,
    # Output directory
    "output_dir": "roman_pixel_586797_outputs",
}

parser = argparse.ArgumentParser(description="Roman Carina Cutout Pipeline")
parser.add_argument(
    "--size",
    type=int,    
    default=CONFIG.get("cutout_size_px", 200),
    help="Cutout width/height in pixels (default: 200)",
)
args, _ = parser.parse_known_args()
CONFIG["cutout_size_px"] = args.size


# ==============================================================================
# 2. ROMAN MULTI-FILTER FETCH & CUTOUT EXTRACTION
# ==============================================================================
def query_roman_observations(ra_deg: float, dec_deg: float, radius_deg: float) -> pd.DataFrame:
    """Query MAST for public Roman L3/L2 imaging observations near the target."""
    coord = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg, frame="icrs")
    print(f"[MAST] Querying Roman archive around RA={ra_deg:.4f} deg, Dec={dec_deg:.4f} deg...")

    obs_table = Observations.query_criteria(
        coordinates=coord,
        radius=radius_deg * u.deg,
        obs_collection="ROMAN",
        dataproduct_type="image",
        calib_level=[3, 2],
    )

    if len(obs_table) == 0:
        raise RuntimeError(
            "No public Roman observations found at these coordinates yet. "
            "Confirm the MAST data release has gone live and retry."
        )

    df = obs_table.to_pandas()
    # Prioritize Level 3 coadds over Level 2 exposures
    df = df.sort_values(by=["calib_level"], ascending=False).reset_index(drop=True)
    print(f"[MAST] Found {len(df)} Roman observation records.")
    return df

def point_in_s_region(s_region_str, ra_deg, dec_deg):
    """Fast check whether (ra_deg, dec_deg) lies inside a MAST STC-S polygon string."""
    if not isinstance(s_region_str, str) or "POLYGON" not in s_region_str.upper():
        return True
    try:
        from matplotlib.path import Path as MplPath
        tokens = s_region_str.replace("(", " ").replace(")", " ").split()
        nums = []
        for tok in tokens:
            try:
                nums.append(float(tok))
            except ValueError:
                continue
        if len(nums) >= 6 and len(nums) % 2 == 0:
            verts = np.array(nums, dtype=float).reshape(-1, 2)
            # Small padding (~0.01 deg) to avoid edge rounding rejections
            return MplPath(verts).contains_point((ra_deg, dec_deg), radius=0.01)
    except Exception:
        pass
    return True


def extract_roman_cutout_for_filter(obs_df, filt, ra_deg, dec_deg, cutout_size, out_dir):
    """Find the exact Roman sky-cell tile covering (RA, Dec) and extract a cutout."""

    sub = obs_df[
        obs_df["filters"].astype(str).str.upper().str.contains(filt.upper(), na=False)
    ].copy()
    if sub.empty:
        print(f"[Roman {filt}] No matching observation records.")
        return None

    # Filter by spatial footprint polygon (s_region) first so we don't download wrong tiles
    if "s_region" in sub.columns:
        in_poly = sub["s_region"].apply(lambda sr: point_in_s_region(sr, ra_deg, dec_deg))
        if in_poly.any():
            sub = sub[in_poly].copy()

    # Sort closest to target center & highest calibration level (Level 3 coadds first)
    url_col = "dataURL" if "dataURL" in sub.columns else ("obs_id" if "obs_id" in sub.columns else sub.columns[0])
    sub["is_coadd"] = sub[url_col].astype(str).str.contains("_coadd.asdf", na=False)
    if "s_ra" in sub.columns and "s_dec" in sub.columns:
        sub["dist_deg"] = np.hypot(
            (sub["s_ra"].astype(float) - ra_deg) * np.cos(np.radians(dec_deg)),
            sub["s_dec"].astype(float) - dec_deg,
        )
    else:
        sub["dist_deg"] = 0.0

    sub = sub.sort_values(
        by=["is_coadd", "calib_level", "dist_deg"],
        ascending=[False, False, True],
    )

    print(f"[Roman {filt}] Checking {len(sub)} footprint-matched tile(s)...")

    for _, row in sub.iterrows():
        prod_name = str(row.get(url_col, "unknown")).split("/")[-1]
        try:
            from astropy.table import Table
            obs_table = Table.from_pandas(row.to_frame().T)
            prod_list = Observations.get_product_list(obs_table)
            
            asdf_prods = prod_list[
            [str(fn).endswith(".asdf") and not str(fn).endswith("_segm.asdf") for fn in prod_list["productFilename"]]
            ]
            if len(asdf_prods) == 0:
                continue

            # Prefer _coadd.asdf science product
            coadd_mask = [str(fn).endswith("_coadd.asdf") for fn in asdf_prods["productFilename"]]
            target_prods = asdf_prods[coadd_mask] if any(coadd_mask) else asdf_prods[:1]

            Observations.disable_cloud_dataset()
            os.makedirs("F:/rdl", exist_ok=True)
            dl_table = Observations.download_products(
                target_prods[:1],
                download_dir="F:/rdl",
                flat=True,
                cache=True,
            )

            if len(dl_table) == 0:
                continue

            local_file = Path(dl_table["Local Path"][0])
            res = slice_local_roman_asdf(local_file, filt, ra_deg, dec_deg, cutout_size)
            if res is not None:
                print(f"[Roman {filt}] Matched sky-cell tile: {local_file.name}")
                return res
            else:
                print(f"[Roman {filt}] Skipping {local_file.name} (coordinates outside tile bounds).")
        except Exception as exc:
            print(f"[Roman {filt}] Skipping {prod_name} ({exc})")

    print(f"[Roman {filt}] No tile contained RA={ra_deg:.4f}, Dec={dec_deg:.4f}.")
    return None

def get_roman_mjysr_conversion(dm):
    """Return (mjysr_per_unit, sr_per_px) from Roman datamodel metadata."""
    sr_per_px = ((0.11 / 3600.0) * (np.pi / 180.0)) ** 2  # ~2.844e-13 sr/px at 0.11"/px
    mjysr_per_unit = 1.0
    try:
        phot = dm.meta.photometry
        if hasattr(phot, "pixelarea_steradians") and phot.pixelarea_steradians is not None:
            sr_per_px = float(phot.pixelarea_steradians)
        if hasattr(phot, "conversion_megajanskys") and phot.conversion_megajanskys is not None:
            mjysr_per_unit = float(phot.conversion_megajanskys)
    except Exception:
        pass
    return mjysr_per_unit, sr_per_px

def slice_local_roman_asdf(local_file, filt, ra_deg, dec_deg, cutout_size):
    """Open a local Roman .asdf file and slice a cutout if (RA, Dec) lies inside its bounds."""
    with rdm.open(local_file) as dm:
        data = np.array(dm.data, dtype=np.float32)
        wcs_obj = dm.meta.wcs
        x_cen, y_cen = wcs_obj.world_to_pixel_values(ra_deg, dec_deg)

        # Reject tiles where (RA, Dec) falls outside the sky-cell projection
        if not (np.isfinite(x_cen) and np.isfinite(y_cen)):
            return None

        x_cen, y_cen = int(round(float(x_cen))), int(round(float(y_cen)))
        ny, nx = data.shape
        if not (0 <= x_cen < nx and 0 <= y_cen < ny):
            return None

        half = cutout_size // 2
        y0, y1 = max(0, y_cen - half), min(ny, y_cen + half)
        x0, x1 = max(0, x_cen - half), min(nx, x_cen + half)

        cutout_data = np.full((cutout_size, cutout_size), np.nan, dtype=np.float32)
        dy0 = y0 - (y_cen - half)
        dx0 = x0 - (x_cen - half)
        cutout_data[dy0 : dy0 + (y1 - y0), dx0 : dx0 + (x1 - x0)] = data[y0:y1, x0:x1]

        # Reject tiles that are completely empty/NaN at this edge
        if not np.any(np.isfinite(cutout_data)):
            return None

        mjysr_per_unit, sr_per_px = get_roman_mjysr_conversion(dm)
    
        cutout_wcs = WCS(naxis=2)
        cutout_wcs.wcs.crpix = [cutout_size / 2.0 + 0.5, cutout_size / 2.0 + 0.5]
        cutout_wcs.wcs.cdelt = [-0.11 / 3600.0, 0.11 / 3600.0]
        cutout_wcs.wcs.crval = [float(ra_deg), float(dec_deg)]
        cutout_wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
        cutout_wcs.wcs.cunit = ["deg", "deg"]

        return {
            "filter": filt,
            "data": cutout_data,
            "wcs": cutout_wcs,
            "photmjsr": mjysr_per_unit,
            "pixelarea_sr": sr_per_px,
            "mjysr_per_unit": mjysr_per_unit,
            "sr_per_px": sr_per_px,
            "source_file": local_file.name,
        }


def extract_roman_phot_meta(dm) -> tuple[float, float]:
    """Read conversion_megajanskys (PHOTMJSR) and pixelarea_steradians from Roman datamodel."""
    photmjsr = 1.0
    pix_sr = (CONFIG["roman_pixel_scale_arcsec"] / 206265.0) ** 2
    try:
        if hasattr(dm.meta, "photometry"):
            if getattr(dm.meta.photometry, "conversion_megajanskys", None) is not None:
                photmjsr = float(dm.meta.photometry.conversion_megajanskys)
            if getattr(dm.meta.photometry, "pixelarea_steradians", None) is not None:
                pix_sr = float(dm.meta.photometry.pixelarea_steradians)
    except Exception:
        pass
    return photmjsr, pix_sr


def build_tan_wcs(ra_deg: float, dec_deg: float, shape: tuple[int, int], pixel_scale_arcsec: float) -> WCS:
    """Create a standard FITS TAN WCS centered at (ra_deg, dec_deg)."""
    ny, nx = shape
    w = WCS(naxis=2)
    w.wcs.crpix = [nx / 2.0 + 0.5, ny / 2.0 + 0.5]
    w.wcs.cdelt = np.array([-pixel_scale_arcsec / 3600.0, pixel_scale_arcsec / 3600.0])
    w.wcs.crval = [ra_deg, dec_deg]
    w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    w.wcs.cunit = ["deg", "deg"]
    return w


# ==============================================================================
# 3. HUBBLE (HST) & WEBB (JWST) AUTOMATIC CUTOUT & REPROJECTION
# ==============================================================================
def fetch_and_reproject_ancillary(
    mission: str,
    ra_deg: float,
    dec_deg: float,
    target_wcs,
    target_shape: tuple[int, int],
    work_dir: Path,
):
    """Query MAST for overlapping HST or JWST calibrated FITS images and reproject onto Roman."""
    coord = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg, frame="icrs")
    print(f"[MAST] Searching for overlapping {mission} mosaics...")

    try:
        obs_table = Observations.query_criteria(
            coordinates=coord,
            radius=0.05 * u.deg,
            obs_collection=mission,
            dataproduct_type="image",
            calib_level=3,
        )
    except Exception as exc:
        print(f"  [{mission}] MAST query failed: {exc}")
        return None

    if len(obs_table) == 0:
        print(f"  [{mission}] No overlapping Level 3 mosaics at these coordinates.")
        return None

    products = Observations.get_product_list(obs_table[:5])
    prod_df = products.to_pandas()

    suffix = "_i2d.fits" if mission == "JWST" else "_drz.fits"
    cand = prod_df[prod_df["productFilename"].astype(str).str.endswith(suffix)]
    if len(cand) == 0:
        cand = prod_df[prod_df["productFilename"].astype(str).str.endswith(".fits")]
    if len(cand) == 0:
        print(f"  [{mission}] No calibrated FITS files found.")
        return None

    chosen_name = cand.iloc[0]["productFilename"]
    print(f"  [{mission}] Downloading {chosen_name}...")
    manifest = Observations.download_products(
        products[products["productFilename"] == chosen_name],
        download_dir=str(work_dir / f"{mission.lower()}_downloads"),
    )
    fits_path = Path(manifest["Local Path"][0])

    with fits.open(fits_path) as hdul:
        sci_ext = "SCI" if "SCI" in hdul else 0
        data = np.array(hdul[sci_ext].data, dtype=np.float32)
        header = hdul[sci_ext].header
        wcs_in = WCS(header)

        # Convert HST counts/s to approximate MJy/sr if PHOTFLAM/PHOTPLAM exist
        if mission == "HST" and "PHOTFLAM" in header and "PHOTPLAM" in header:
            photflam = float(header["PHOTFLAM"])
            photplam = float(header["PHOTPLAM"])
            # f_nu (Jy) = 3.33564e4 * photflam * photplam^2 * (counts/s)
            jy_per_count = 3.33564e4 * photflam * (photplam ** 2)
            pix_scale_deg = np.abs(header.get("CD1_1", header.get("CDELT1", 0.04 / 3600.0)))
            pix_sr = np.deg2rad(pix_scale_deg) ** 2
            data = (data * jy_per_count * 1e-6) / max(pix_sr, 1e-18)

        # Pre-crop around target coordinate before reprojecting to save memory & time
        try:
            cut2d = Cutout2D(data, position=coord, size=(40 * u.arcsec, 40 * u.arcsec), wcs=wcs_in, mode="partial")
            sub_data = cut2d.data
            sub_wcs = cut2d.wcs
        except Exception:
            sub_data = data
            sub_wcs = wcs_in

        aligned_data, footprint = reproject_adaptive(
            (sub_data, sub_wcs),
            output_projection=target_wcs,
            shape_out=target_shape,
            conserve_flux=True,
        )

    filt_label = str(header.get("FILTER", header.get("FILTER1", mission)))
    print(f"  [{mission}] Reprojected filter {filt_label} onto Roman grid.")
    return {
        "mission": mission,
        "filter": filt_label,
        "data": np.array(aligned_data, dtype=np.float32),
        "footprint": np.array(footprint, dtype=np.float32),
    }


# ==============================================================================
# 4. DEEP F184 + F213 DETECTION STACK & FORCED AB-MAGNITUDE PHOTOMETRY
# ==============================================================================
def subtract_nebular_background(image: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Model and subtract Carina's diffuse nebular glow using Background2D."""
    clean = np.nan_to_num(image, nan=np.nanmedian(image))
    sigma_clip = SigmaClip(sigma=3.0)
    bkg = Background2D(
        clean,
        box_size=(CONFIG["bkg_box_size"], CONFIG["bkg_box_size"]),
        filter_size=(CONFIG["bkg_filter_size"], CONFIG["bkg_filter_size"]),
        sigma_clip=sigma_clip,
        bkg_estimator=MedianBackground(),
    )
    return clean - bkg.background, bkg.background_rms


def flux_mjysr_to_ab_mag(flux_mjysr_sum: float, flux_err_mjysr: float, photmjsr: float, pix_sr: float):
    """Convert integrated pixel sum (MJy/sr) to total Jy and AB magnitude."""
    # Total flux density F_nu in Jy = sum(pixel_val * photmjsr) * 1e6 * pix_sr
    f_jy = flux_mjysr_sum * photmjsr * 1e6 * pix_sr
    f_jy_err = flux_err_mjysr * photmjsr * 1e6 * pix_sr

    if f_jy <= 0 or not np.isfinite(f_jy):
        return np.nan, np.nan, 0.0

    ab_mag = -2.5 * np.log10(f_jy / 3631.0)
    snr = f_jy / f_jy_err if (f_jy_err > 0 and np.isfinite(f_jy_err)) else 0.0
    ab_mag_err = (2.5 / np.log(10.0)) * (1.0 / snr) if snr > 0 else np.nan
    return float(ab_mag), float(ab_mag_err), float(snr)


def run_multi_band_detection_and_photometry(
    roman_layers: dict,
    ref_wcs,
    hst_layer: dict | None,
    jwst_layer: dict | None,
) -> tuple[pd.DataFrame, object, np.ndarray]:
    """
    1. Build an inverse-variance weighted F184 + F213 detection stack.
    2. Detect & deblend faint galaxies and dust-embedded stars on the deep stack.
    3. Measure forced AB magnitudes across F106, F184, F213, HST, and JWST.
    4. Classify embedded protostars (vanishing in F106, bright in F184/F213) vs galaxies.
    """
    bkg_sub = {}
    bkg_rms = {}
    for filt, layer in roman_layers.items():
        sub_img, rms_img = subtract_nebular_background(layer["data"])
        bkg_sub[filt] = sub_img
        bkg_rms[filt] = rms_img

    # Build inverse-variance weighted detection stack from F184 + F213 (or available reddest bands)
    stack_bands = [b for b in ["F184", "F213"] if b in bkg_sub]
    if not stack_bands:
        stack_bands = list(bkg_sub.keys())

    num = np.zeros_like(next(iter(bkg_sub.values())), dtype=np.float64)
    den = np.zeros_like(num, dtype=np.float64)
    for b in stack_bands:
        inv_var = 1.0 / np.maximum(bkg_rms[b] ** 2, 1e-12)
        num += bkg_sub[b] * inv_var
        den += inv_var

    det_image = (num / np.maximum(den, 1e-12)).astype(np.float32)
    det_rms = np.sqrt(1.0 / np.maximum(den, 1e-12)).astype(np.float32)

    # Smooth detection stack slightly to enhance faint extended galaxy halos & embedded stars
    kernel = Gaussian2DKernel(CONFIG["smooth_fwhm_px"] / 2.355)
    convolved_det = convolve(det_image, kernel, normalize_kernel=True)

    segm = detect_sources(
        convolved_det,
        threshold=CONFIG["detect_snr_threshold"] * det_rms,
        npixels=CONFIG["detect_npixels"],
    )

    if segm is None or segm.nlabels == 0:
        print("[Photometry] No sources exceeded detection threshold.")
        return pd.DataFrame(), None, det_image

    segm_deblend = deblend_sources(
        convolved_det,
        segm,
        npixels=CONFIG["detect_npixels"],
        nlevels=CONFIG["deblend_nlevels"],
        contrast=CONFIG["deblend_contrast"],
        progress_bar=False,
    )

    # Measure morphology on the deep detection stack
    base_cat = SourceCatalog(det_image, segm_deblend, error=det_rms)
    req_cols = [
       "label",
       "area",
       "x_centroid",
       "y_centroid",
       "fwhm",
       "ellipticity",
       "kron_radius",
       "orientation",
    ]
    base_tbl = base_cat.to_table(columns=req_cols).to_pandas()

    # Forced photometry on each Roman filter (F106, F184, F213)
    band_fluxes = {}
    band_errors = {}
    for filt, sub_img in bkg_sub.items():
        f_cat = SourceCatalog(sub_img, segm_deblend, error=bkg_rms[filt])
        f_tbl = f_cat.to_table().to_pandas()
        band_fluxes[filt] = f_tbl["kron_flux"].values
    
        if "kron_fluxerr" in f_tbl.columns:
            band_errors[filt] = f_tbl["kron_fluxerr"].values
        else:
            band_errors[filt] = np.sqrt(np.maximum(f_tbl["area"].values, 1.0)) * float(np.nanstd(sub_img))
    
    # Forced photometry on aligned HST & JWST layers if present
    hst_flux, hst_err = None, None
    if hst_layer is not None:
        hst_sub, hst_rms = subtract_nebular_background(hst_layer["data"])
        h_cat = SourceCatalog(hst_sub, segm_deblend, error=hst_rms)
        h_tbl = h_cat.to_table().to_pandas()
        hst_flux = h_tbl["kron_flux"].values
        hst_err = h_tbl["kron_fluxerr"].values

    jwst_flux, jwst_err = None, None
    if jwst_layer is not None:
        jwst_sub, jwst_rms = subtract_nebular_background(jwst_layer["data"])
        j_cat = SourceCatalog(jwst_sub, segm_deblend, error=jwst_rms)
        j_tbl = j_cat.to_table().to_pandas()
        jwst_flux = j_tbl["kron_flux"].values
        jwst_err = j_tbl["kron_fluxerr"].values

    # Convert pixel centroids to sky coordinates (RA, Dec)
    x_pix = base_tbl["x_centroid"].values if "x_centroid" in base_tbl.columns else 0.5 * (base_tbl["bbox_xmin"].values + base_tbl["bbox_xmax"].values)
    y_pix = base_tbl["y_centroid"].values if "y_centroid" in base_tbl.columns else 0.5 * (base_tbl["bbox_ymin"].values + base_tbl["bbox_ymax"].values)
    ra_vals, dec_vals = ref_wcs.pixel_to_world_values(x_pix, y_pix)

    records = []
    pix_sr_default = (CONFIG["roman_pixel_scale_arcsec"] / 206265.0) ** 2

    for i in range(len(base_tbl)):
        area_val = float(base_tbl.loc[i, "area"]) if "area" in base_tbl.columns else 4.0
        row = {
            "id": int(base_tbl.loc[i, "label"]),
            "x_px": float(x_pix[i]),
            "y_px": float(y_pix[i]),
            "ra_deg": float(ra_vals[i]),
            "dec_deg": float(dec_vals[i]),
            "fwhm_px": float(base_tbl.loc[i, "fwhm"]) if "fwhm" in base_tbl.columns else float(np.sqrt(max(area_val, 1.0) / np.pi) * 2.0),
            "ellipticity": float(base_tbl.loc[i, "ellipticity"]) if "ellipticity" in base_tbl.columns else 0.0,
            "kron_radius_px": float(base_tbl.loc[i, "kron_radius"]) if "kron_radius" in base_tbl.columns else 2.5,
            "orientation_deg": float(base_tbl.loc[i, "orientation"]) if "orientation" in base_tbl.columns else 0.0,
        }

        # Roman AB magnitudes & SNRs per filter
        for filt in CONFIG["roman_filters"]:
            if filt in band_fluxes:
                pm = roman_layers[filt]["photmjsr"]
                psr = roman_layers[filt]["pixelarea_sr"]
                mag, mag_err, snr = flux_mjysr_to_ab_mag(
                    band_fluxes[filt][i], band_errors[filt][i], pm, psr
                )
                row[f"{filt.lower()}_ab_mag"] = mag
                row[f"{filt.lower()}_ab_mag_err"] = mag_err
                row[f"{filt.lower()}_snr"] = snr
            else:
                row[f"{filt.lower()}_ab_mag"] = np.nan
                row[f"{filt.lower()}_ab_mag_err"] = np.nan
                row[f"{filt.lower()}_snr"] = np.nan

        # HST & JWST forced AB magnitudes
        if hst_flux is not None:
            h_mag, h_err, _ = flux_mjysr_to_ab_mag(hst_flux[i], hst_err[i], 1.0, pix_sr_default)
            row["hst_ab_mag"] = h_mag
            row["hst_ab_mag_err"] = h_err
        else:
            row["hst_ab_mag"] = np.nan
            row["hst_ab_mag_err"] = np.nan

        if jwst_flux is not None:
            j_mag, j_err, _ = flux_mjysr_to_ab_mag(jwst_flux[i], jwst_err[i], 1.0, pix_sr_default)
            row["jwst_ab_mag"] = j_mag
            row["jwst_ab_mag_err"] = j_err
        else:
            row["jwst_ab_mag"] = np.nan
            row["jwst_ab_mag_err"] = np.nan

        # Color indices for dust-embedded protostars & high-z galaxies
        f106_mag = row["f106_ab_mag"]
        f184_mag = row["f184_ab_mag"]
        f213_mag = row["f213_ab_mag"]

        row["color_f106_minus_f213"] = (
            f106_mag - f213_mag if (np.isfinite(f106_mag) and np.isfinite(f213_mag)) else np.nan
        )
        row["color_f184_minus_f213"] = (
            f184_mag - f213_mag if (np.isfinite(f184_mag) and np.isfinite(f213_mag)) else np.nan
        )
        row["color_roman_minus_jwst"] = (
            f213_mag - row["jwst_ab_mag"]
            if (np.isfinite(f213_mag) and np.isfinite(row["jwst_ab_mag"]))
            else np.nan
        )
        row["color_hst_minus_roman"] = (
            row["hst_ab_mag"] - f184_mag
            if (np.isfinite(row["hst_ab_mag"]) and np.isfinite(f184_mag))
            else np.nan
        )

        # Classification logic
        is_extended = (row["fwhm_px"] >= CONFIG["galaxy_fwhm_min_px"]) or (
            row["ellipticity"] >= CONFIG["galaxy_ellipticity_min"]
        )
        # Vanishes or ultra-faint in F106 (1.06 um) while blazing brightly in F213 (2.13 um)
        is_f106_dropout = (
            (row["f106_snr"] < CONFIG["embedded_f106_snr_max"] or not np.isfinite(f106_mag))
            and (row["f213_snr"] >= 5.0 and np.isfinite(f213_mag))
        )
        is_heavily_reddened = (
            np.isfinite(row["color_f106_minus_f213"])
            and row["color_f106_minus_f213"] >= CONFIG["embedded_f106_f213_color_min"]
        )
        is_ir_excess = (
            np.isfinite(row["color_roman_minus_jwst"])
            and row["color_roman_minus_jwst"] >= CONFIG["ir_excess_roman_jwst_min"]
        ) or (
            np.isfinite(row["color_hst_minus_roman"])
            and row["color_hst_minus_roman"] >= CONFIG["optical_dropout_hst_roman_min"]
        )

        # Bright foreground stars have diffraction spikes that inflate FWHM; keep them as point_star
        mag_213 = row.get("f213_ab_mag", np.nan)
        is_bright_star = np.isfinite(mag_213) and (mag_213 < 20.5) and (row["ellipticity"] < 0.45)
        
        is_coherent_galaxy = (
            (not is_bright_star)
            and (row["fwhm_px"] > 2.4)
            and (row["ellipticity"] < 0.65)
            and (np.isfinite(mag_213) and mag_213 < 25.2)
        )
        is_extended = is_coherent_galaxy
                
        if is_bright_star:
            is_extended = False

        if (is_f106_dropout or is_heavily_reddened) and not is_extended:
            src_class = "embedded_protostar"
        elif is_extended and is_ir_excess:
            src_class = "red_ir_galaxy"
        elif is_extended:
            src_class = "candidate_galaxy"
        else:
            src_class = "point_star"

        row["classification"] = src_class
        records.append(row)

    cat_df = pd.DataFrame(records)
    print(
        f"[Photometry] Cataloged {len(cat_df)} sources: "
        f"{(cat_df['classification'] == 'embedded_protostar').sum()} embedded_protostar, "
        f"{cat_df['classification'].isin(['candidate_galaxy', 'red_ir_galaxy']).sum()} galaxy candidates, "
        f"{(cat_df['classification'] == 'point_star').sum()} point_star."
    )
    return cat_df, segm_deblend, det_image


# ==============================================================================
# 5. DS9 / ALADIN .REG REGION EXPORTER
# ==============================================================================
def export_ds9_region_file(cat_df: pd.DataFrame, reg_path: Path) -> None:
    """Write a color-coded FK5 celestial region file for SAOImageDS9 and Aladin."""
    color_map = {
        "embedded_protostar": "magenta",
        "red_ir_galaxy": "yellow",
        "candidate_galaxy": "green",
        "point_star": "cyan",
    }

    lines = [
        "# Region file format: DS9 version 4.1",
        f"# Target: {CONFIG['target_name']} (RA={CONFIG['target_ra_deg']}, Dec={CONFIG['target_dec_deg']})",
        'global dashlist=8 3 width=2 font="helvetica 9 normal roman" select=1 highlite=1',
        "fk5",
    ]

    for _, row in cat_df.iterrows():
        cls = row["classification"]
        color = color_map.get(cls, "white")
        ra = row["ra_deg"]
        dec = row["dec_deg"]
        # Convert Kron radius in pixels to arcseconds
        r_arcsec = max(row["kron_radius_px"] * CONFIG["roman_pixel_scale_arcsec"], 0.35)
        b_arcsec = r_arcsec * max(1.0 - row["ellipticity"], 0.3)
        angle = row["orientation_deg"]

        mag_val = row["f213_ab_mag"] if np.isfinite(row["f213_ab_mag"]) else row["f184_ab_mag"]
        mag_str = f"{mag_val:.2f}" if np.isfinite(mag_val) else "N/A"
        label = f"#{int(row['id'])} {cls} (mAB={mag_str})"

        if cls in ("candidate_galaxy", "red_ir_galaxy"):
            lines.append(
                f'ellipse({ra:.7f},{dec:.7f},{r_arcsec:.3f}",{b_arcsec:.3f}",{angle:.1f}) '
                f"# color={color} text={{{label}}}"
            )
        else:
            lines.append(
                f'circle({ra:.7f},{dec:.7f},{r_arcsec:.3f}") '
                f"# color={color} text={{{label}}}"
            )

    reg_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[Export] Saved DS9 / Aladin region file -> {reg_path}")

if len(cat_df) > 0:
    csv_path = out_dir / f"{prefix}_source_catalog.csv"
    cat_df.to_csv(csv_path, index=False)
    print(f"[Export] Saved source catalog CSV -> {csv_path}")
    export_ds9_region_file(cat_df, out_dir / f"{prefix}_sources.reg")
    export_sources_json(cat_df, out_dir / "sources.json")


def export_sources_json(cat_df: pd.DataFrame, json_path: Path) -> None:
    """Export source catalog to browser-safe JSON for the interactive JS cutout viewer."""

    def clean_val(val):
        if val is None or isinstance(val, (bool, str)):
            return val
        if isinstance(val, (np.integer, int)):
            return int(val)
        if isinstance(val, (np.floating, float)):
            fval = float(val)
            return None if not math.isfinite(fval) else round(fval, 6)
        return str(val)

    sources_list = []
    for _, row in cat_df.iterrows():
        sources_list.append({
            "id": clean_val(row["id"]),
            "x_px": clean_val(row["x_px"]),
            "y_px": clean_val(row["y_px"]),
            "ra_deg": clean_val(row["ra_deg"]),
            "dec_deg": clean_val(row["dec_deg"]),
            "f106_ab_mag": clean_val(row.get("f106_ab_mag")),
            "f184_ab_mag": clean_val(row.get("f184_ab_mag")),
            "f213_ab_mag": clean_val(row.get("f213_ab_mag")),
            "color_f106_minus_f213": clean_val(row.get("color_f106_minus_f213")),
            "fwhm_px": clean_val(row["fwhm_px"]),
            "ellipticity": clean_val(row["ellipticity"]),
            "kron_radius_px": clean_val(row["kron_radius_px"]),
            "classification": clean_val(row["classification"]),
        })

    payload = {
        "target": CONFIG["target_name"],
        "pixel_id": int(CONFIG["pixel_id"]),
        "cutout_size_px": int(CONFIG["cutout_size_px"]),
        "pixel_scale_arcsec": float(CONFIG["roman_pixel_scale_arcsec"]),
        "source_count": len(sources_list),
        "sources": sources_list,
    }

    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"[Export] Saved interactive web catalog JSON -> {json_path}")

# ==============================================================================
# 6. MULTI-EXTENSION FITS & DIAGNOSTIC VISUALIZATION
# ==============================================================================
def save_multi_extension_fits(
    roman_layers: dict,
    ref_wcs: WCS,
    hst_layer: dict | None,
    jwst_layer: dict | None,
    det_image: np.ndarray,
    fits_out_path: Path,
) -> None:
    """Save all aligned Roman bands, detection stack, and HST/JWST layers into one FITS cube."""
    primary = fits.PrimaryHDU()
    primary.header["TARGET"] = CONFIG["target_name"].encode("ascii", "replace").decode("ascii")
    primary.header["PIXID"] = CONFIG["pixel_id"]
    primary.header["RA_TARG"] = CONFIG["target_ra_deg"]
    primary.header["DEC_TARG"] = CONFIG["target_dec_deg"]

    hdus = [primary]
    base_hdr = ref_wcs.to_header()

    for filt, layer in roman_layers.items():
        hdr = base_hdr.copy()
        hdr["EXTNAME"] = f"ROMAN_{filt}"
        hdr["FILTER"] = filt
        hdr["PHOTMJSR"] = layer["photmjsr"]
        hdr["BUNIT"] = "MJy/sr"
        hdus.append(fits.ImageHDU(data=layer["data"].astype(np.float32), header=hdr))

    det_hdr = base_hdr.copy()
    det_hdr["EXTNAME"] = "ROMAN_DET_STACK"
    det_hdr["COMMENT"] = "Inverse-variance weighted F184 + F213 detection stack"
    hdus.append(fits.ImageHDU(data=det_image.astype(np.float32), header=det_hdr))

    if hst_layer is not None:
        h_hdr = base_hdr.copy()
        h_hdr["EXTNAME"] = "HST_ALIGNED"
        h_hdr["FILTER"] = hst_layer["filter"]
        hdus.append(fits.ImageHDU(data=hst_layer["data"].astype(np.float32), header=h_hdr))

    if jwst_layer is not None:
        j_hdr = base_hdr.copy()
        j_hdr["EXTNAME"] = "JWST_ALIGNED"
        j_hdr["FILTER"] = jwst_layer["filter"]
        hdus.append(fits.ImageHDU(data=jwst_layer["data"].astype(np.float32), header=j_hdr))

    fits.HDUList(hdus).writeto(fits_out_path, overwrite=True)
    print(f"[Export] Saved aligned multi-extension FITS -> {fits_out_path}")


def save_diagnostic_composite(
    roman_layers: dict,
    det_image: np.ndarray,
    cat_df: pd.DataFrame,
    png_out_path: Path,
) -> None:
    """Create a 4-panel figure comparing F106 (dust-blocked), F213 (dust-piercing), Stack + Overlay, and RGB."""
    fig, axes = plt.subplots(2, 2, figsize=(12, 11), dpi=160)
    fig.suptitle(
        f"{CONFIG['target_name']} — Multi-Filter Dust Penetration & Source Catalog",
        fontsize=13,
        fontweight="bold",
    )

    f106 = roman_layers.get("F106", next(iter(roman_layers.values())))["data"]
    f184 = roman_layers.get("F184", next(iter(roman_layers.values())))["data"]
    f213 = roman_layers.get("F213", next(iter(roman_layers.values())))["data"]

    # Panel 1: Short-wavelength F106 (1.06 um — embedded stars vanish behind dust)
    ax = axes[0, 0]
    norm106 = simple_norm(np.nan_to_num(f106), "asinh", percent=99.0)
    ax.imshow(f106, origin="lower", cmap="inferno", norm=norm106)
    ax.set_title("Roman F106 (1.06 µm — Dust Obscured)")
    ax.set_xlabel("X (pixels)")
    ax.set_ylabel("Y (pixels)")

    # Panel 2: Long-wavelength F213 (2.13 um — embedded stars blaze through dust)
    ax = axes[0, 1]
    norm213 = simple_norm(np.nan_to_num(f213), "asinh", percent=99.0)
    ax.imshow(f213, origin="lower", cmap="inferno", norm=norm213)
    ax.set_title("Roman F213 (2.13 µm — Dust Piercing)")
    ax.set_xlabel("X (pixels)")
    ax.set_ylabel("Y (pixels)")

    # Panel 3: F184 + F213 Detection Stack with Classification Overlays
    ax = axes[1, 0]
    norm_det = simple_norm(np.nan_to_num(det_image), "asinh", percent=99.2)
    ax.imshow(det_image, origin="lower", cmap="gray_r", norm=norm_det)
    ax.set_title("F184+F213 Stack & Detections (Magenta=Embedded, Green=Galaxy)")
    ax.set_xlabel("X (pixels)")
    ax.set_ylabel("Y (pixels)")

    color_map = {
        "embedded_protostar": "#ff00ff",
        "red_ir_galaxy": "#ffd700",
        "candidate_galaxy": "#00e676",
        "point_star": "#00e5ff",
    }
    if len(cat_df) > 0:
        for _, row in cat_df.iterrows():
            c = color_map.get(row["classification"], "white")
            r = max(row["kron_radius_px"], 3.0)
            ell = Ellipse(
                xy=(row["x_px"], row["y_px"]),
                width=2 * r,
                height=2 * r * max(1.0 - row["ellipticity"], 0.35),
                angle=row["orientation_deg"],
                edgecolor=c,
                facecolor="none",
                lw=1.2,
            )
            ax.add_patch(ell)

    # Panel 4: Multi-Filter False-Color RGB (R=F213, G=F184, B=F106)
    ax = axes[1, 1]
    r_img = np.clip(np.nan_to_num(f213) - np.nanpercentile(f213, 10), 0, None)
    g_img = np.clip(np.nan_to_num(f184) - np.nanpercentile(f184, 10), 0, None)
    b_img = np.clip(np.nan_to_num(f106) - np.nanpercentile(f106, 10), 0, None)
    scale = max(np.nanpercentile(r_img, 99.0), 1e-6)
    rgb = make_lupton_rgb(r_img / scale, g_img / scale, b_img / scale, Q=8, stretch=0.4)
    ax.imshow(rgb, origin="lower")
    ax.set_title("Roman 3-Band RGB (R=F213, G=F184, B=F106)")
    ax.set_xlabel("X (pixels)")
    ax.set_ylabel("Y (pixels)")

    plt.tight_layout()
    plt.savefig(png_out_path)
    plt.close(fig)
    print(f"[Export] Saved 4-panel diagnostic figure -> {png_out_path}")


# ==============================================================================
# 7. MAIN PIPELINE EXECUTION
# ==============================================================================
def main():
    out_dir = Path(CONFIG["output_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    ra = CONFIG["target_ra_deg"]
    dec = CONFIG["target_dec_deg"]
    size = CONFIG["cutout_size_px"]

    # Step 1: Query MAST for Roman observations
    obs_df = query_roman_observations(ra, dec, CONFIG["search_radius_deg"])

    # Step 2: Fetch cutouts for F106, F184, and F213
    raw_layers = {}
    for filt in CONFIG["roman_filters"]:
        res = extract_roman_cutout_for_filter(obs_df, filt, ra, dec, size, out_dir)
        if res is not None:
            raw_layers[filt] = res

    if not raw_layers:
        raise RuntimeError("Could not extract any Roman filter cutouts.")

    # Step 3: Establish reference WCS grid (prefer F184) and align all Roman bands onto it
    ref_filt = CONFIG["reference_filter"] if CONFIG["reference_filter"] in raw_layers else next(iter(raw_layers.keys()))
    ref_shape = raw_layers[ref_filt]["data"].shape
    ref_wcs = build_tan_wcs(ra, dec, ref_shape, CONFIG["roman_pixel_scale_arcsec"])

    aligned_roman = {}
    for filt, layer in raw_layers.items():
        if filt == ref_filt:
            aligned_roman[filt] = {
                "data": layer["data"],
                "photmjsr": layer["photmjsr"],
                "pixelarea_sr": layer["pixelarea_sr"],
            }
        else:
            in_wcs = layer["wcs"] if isinstance(layer["wcs"], WCS) else build_tan_wcs(
                ra, dec, layer["data"].shape, CONFIG["roman_pixel_scale_arcsec"]
            )
            reproj_data, _ = reproject_adaptive(
                (layer["data"], in_wcs),
                output_projection=ref_wcs,
                shape_out=ref_shape,
                conserve_flux=True,
            )
            aligned_roman[filt] = {
                "data": np.array(reproj_data, dtype=np.float32),
                "photmjsr": layer["photmjsr"],
                "pixelarea_sr": layer["pixelarea_sr"],
            }

    if "F213" in aligned_roman:
        f213_norm = simple_norm(aligned_roman["F213"]["data"], stretch="asinh", percent=99.5)
        plt.imsave(out_dir / "cutout_f213.png", f213_norm(aligned_roman["F213"]["data"], cmap="inferno", origin="lower")

    # Step 4: Automatically fetch & reproject overlapping HST and JWST mosaics
    hst_layer = fetch_and_reproject_ancillary("HST", ra, dec, ref_wcs, ref_shape, out_dir)
    jwst_layer = fetch_and_reproject_ancillary("JWST", ra, dec, ref_wcs, ref_shape, out_dir)

    # Step 5: Run deep F184+F213 detection stack & forced AB-magnitude photometry
    cat_df, _, det_image = run_multi_band_detection_and_photometry(
        aligned_roman, ref_wcs, hst_layer, jwst_layer
    )

    # Step 6: Export FITS cube, CSV catalog, DS9/Aladin .reg file, and diagnostic PNG
    prefix = f"pixel_{CONFIG['pixel_id']}"
    save_multi_extension_fits(
        aligned_roman, ref_wcs, hst_layer, jwst_layer, det_image, out_dir / f"{prefix}_multi_obs_aligned.fits"
    )

    if len(cat_df) > 0:
        csv_path = out_dir / f"{prefix}_source_catalog.csv"
        cat_df.to_csv(csv_path, index=False)
        print(f"[Export] Saved source catalog CSV -> {csv_path}")
        export_ds9_region_file(cat_df, out_dir / f"{prefix}_sources.reg")

    save_diagnostic_composite(
        aligned_roman, det_image, cat_df, out_dir / f"{prefix}_multi_obs_composite.png"
    )
    print("[Done] Unified Roman multi-filter + HST/JWST pipeline complete.")


if __name__ == "__main__":
    main()
