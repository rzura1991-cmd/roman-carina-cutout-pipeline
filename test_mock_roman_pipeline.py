"""
Standalone Mock-Data Test Script for Roman Pixel #586797 Pipeline
----------------------------------------------------------------
Generates synthetic 200x200 surface-brightness cutouts (MJy/sr) with a realistic
Astropy TAN WCS centered at Carina Nebula / Gum 31 Pixel #586797
(RA = 158.7438 deg, Dec = -58.6254 deg, 0.11"/pixel), injects:
  1. Steep nebular dust gradient + diffuse emission + realistic read/sky noise
  2. Unreddened foreground field stars (visible across F106, F184, F213, HST, JWST)
  3. Heavily dust-embedded protostars (vanishing in F106, blazing in F184 & F213)
  4. Extended background galaxies (elliptical Sersic-like profiles, red IR colors)

Then executes the exact inverse-variance stacking, Background2D subtraction,
photutils segmentation/deblending, AB-magnitude calibration, classification,
and multi-format exports (FITS cube, CSV catalog, DS9 .reg file, 4-panel PNG)
without touching the network or MAST archive.
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from astropy.io import fits
from astropy.wcs import WCS
from astropy.visualization import make_lupton_rgb, simple_norm
from astropy.convolution import Gaussian2DKernel, convolve

from photutils.background import Background2D, MedianBackground
from photutils.segmentation import detect_sources, deblend_sources, SourceCatalog


MOCK_CONFIG = {
    "target_name": "Carina_Nebula_Gum31_Pixel_586797_MOCK",
    "target_ra_deg": 158.7438,
    "target_dec_deg": -58.6254,
    "cutout_size_px": 200,
    "pixel_scale_arcsec": 0.11,
    "random_seed": 42,
    # Detection & photometry tuning (mirrors roman_pixel_pipeline.py)
    "bkg_box_size": 24,
    "bkg_filter_size": 3,
    "detect_snr_threshold": 1.6,
    "detect_npixels": 6,
    "smooth_fwhm_px": 2.2,
    "deblend_nlevels": 32,
    "deblend_contrast": 0.002,
    # Classification thresholds
    "galaxy_min_fwhm_px": 2.25,
    "galaxy_min_ellip": 0.22,
    "embedded_f106_f213_min_mag": 1.5,
    "embedded_f106_max_snr": 3.0,
    "output_dir": "./mock_roman_outputs",
}

def test_mock_roman_pipeline_custom_size(tmp_path):
    """Verify offline mock pipeline runs cleanly with a custom 100x100 cutout size."""
    cfg = dict(MOCK_CONFIG)
    cfg["cutout_size_px"] = 100
    cfg["output_dir"] = str(tmp_path)

    run_mock_pipeline(cfg)

    expected_files = [
        tmp_path / "mock_pixel_586797_aligned.fits",
        tmp_path / "mock_pixel_586797_catalog.csv",
        tmp_path / "mock_pixel_586797_sources.reg",
        tmp_path / "mock_pixel_586797_composite.png",
    ]
    for fpath in expected_files:
        assert fpath.exists() and fpath.stat().st_size > 0, f"Missing output: {fpath}"

    df = pd.read_csv(tmp_path / "mock_pixel_586797_catalog.csv")
    assert len(df) >= 5, f"Expected >= 5 synthetic sources, got {len(df)}"
    assert "classification" in df.columns


def build_synthetic_wcs(ra_deg: float, dec_deg: float, size_px: int, scale_arcsec: float) -> WCS:
    """Create a 200x200 TAN WCS matching Roman's 0.11 arcsec/pixel plate scale."""
    w = WCS(naxis=2)
    w.wcs.crpix = [size_px / 2.0 + 0.5, size_px / 2.0 + 0.5]
    scale_deg = scale_arcsec / 3600.0
    w.wcs.cdelt = np.array([-scale_deg, scale_deg])
    w.wcs.crval = [ra_deg, dec_deg]
    w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    w.wcs.cunit = ["deg", "deg"]
    return w


def add_gaussian_psf(img: np.ndarray, x0: float, y0: float, peak_mjysr: float, fwhm_px: float):
    """Inject a circular 2D Gaussian point source."""
    yy, xx = np.indices(img.shape)
    sigma = fwhm_px / 2.354820045
    img += peak_mjysr * np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2.0 * sigma ** 2))


def add_elliptical_galaxy(
    img: np.ndarray,
    x0: float,
    y0: float,
    peak_mjysr: float,
    r_eff_px: float,
    ellip: float,
    theta_deg: float,
):
    """Inject an extended exponential-disk galaxy profile."""
    yy, xx = np.indices(img.shape)
    dx = xx - x0
    dy = yy - y0
    th = np.deg2rad(theta_deg)
    xr = dx * np.cos(th) + dy * np.sin(th)
    yr = -dx * np.sin(th) + dy * np.cos(th)
    q = max(0.15, 1.0 - ellip)
    r_ell = np.sqrt(xr ** 2 + (yr / q) ** 2)
    img += peak_mjysr * np.exp(-1.67835 * (r_ell / max(0.5, r_eff_px)))


def generate_mock_datacube(cfg: dict):
    """Synthesize aligned F106, F184, F213, HST, and JWST 200x200 cutouts in MJy/sr."""
    rng = np.random.default_rng(cfg["random_seed"])
    n = cfg["cutout_size_px"]
    yy, xx = np.indices((n, n))

    # Realistic Carina nebular background gradient + wispy filaments
    nebula_base = (
        1.45
        + 0.45 * (xx / n)
        - 0.30 * (yy / n)
        + 0.18 * np.sin(2.0 * np.pi * xx / 110.0) * np.cos(2.0 * np.pi * yy / 95.0)
    )

    layers = {}
    band_configs = {
        "F106": {"bg_scale": 0.65, "noise": 0.048, "fwhm": 1.45},
        "F184": {"bg_scale": 1.00, "noise": 0.036, "fwhm": 1.65},
        "F213": {"bg_scale": 1.25, "noise": 0.034, "fwhm": 1.85},
        "HST":  {"bg_scale": 0.40, "noise": 0.065, "fwhm": 1.35},
        "JWST": {"bg_scale": 1.70, "noise": 0.028, "fwhm": 1.50},
    }

    for band, bcfg in band_configs.items():
        arr = nebula_base * bcfg["bg_scale"] + rng.normal(0.0, bcfg["noise"], size=(n, n))
        layers[band] = arr.astype(np.float32)

    # 1. Foreground unreddened field stars (bright across all bands)
    foreground_stars = [
        (38.0, 42.0, 4.8),
        (152.0, 34.0, 3.5),
        (112.0, 165.0, 5.6),
        (28.0, 148.0, 2.7),
        (172.0, 128.0, 3.1),
    ]
    star_weights = {"HST": 1.35, "F106": 1.15, "F184": 0.90, "F213": 0.78, "JWST": 0.55}
    for x0, y0, base_flux in foreground_stars:
        for band, w_band in star_weights.items():
            add_gaussian_psf(layers[band], x0, y0, base_flux * w_band, band_configs[band]["fwhm"])

    # 2. Dust-embedded protostars (vanish in HST & F106, blaze brightly in F184, F213, JWST)
    embedded_protostars = [
        (98.5, 102.0, 3.9),   # Near center (Pixel #586797 core)
        (74.0, 86.0, 2.6),
        (128.0, 72.0, 3.2),
        (84.0, 134.0, 2.1),
    ]
    proto_weights = {"HST": 0.005, "F106": 0.025, "F184": 1.10, "F213": 1.85, "JWST": 3.40}
    for x0, y0, base_flux in embedded_protostars:
        for band, w_band in proto_weights.items():
            add_gaussian_psf(layers[band], x0, y0, base_flux * w_band, band_configs[band]["fwhm"])

    # 3. Extended background galaxies (elliptical, smooth profile, red IR excess)
    galaxies = [
        (56.0, 112.0, 0.72, 2.9, 0.45, 32.0),
        (142.0, 104.0, 0.64, 2.6, 0.38, -48.0),
        (106.0, 52.0, 0.55, 2.5, 0.50, 70.0),
        (64.0, 168.0, 0.58, 2.7, 0.35, 15.0),
    ]
    gal_weights = {"HST": 0.25, "F106": 0.55, "F184": 1.00, "F213": 1.35, "JWST": 2.10}
    for x0, y0, base_flux, r_eff, ellip, theta in galaxies:
        for band, w_band in gal_weights.items():
            add_elliptical_galaxy(layers[band], x0, y0, base_flux * w_band, r_eff, ellip, theta)

    return layers


def subtract_background(data: np.ndarray, box_size: int, filter_size: int):
    """2D mesh background subtraction for diffuse nebular emission."""
    bkg = Background2D(
        data,
        box_size=(box_size, box_size),
        filter_size=(filter_size, filter_size),
        bkg_estimator=MedianBackground(),
    )
    return data - bkg.background, float(bkg.background_rms_median)


def build_inverse_variance_stack(sub_maps: dict, rms_map: dict):
    """Inverse-variance weighted coadd of F184 + F213."""
    num = np.zeros_like(sub_maps["F184"], dtype=np.float64)
    den = np.zeros_like(sub_maps["F184"], dtype=np.float64)
    for band in ("F184", "F213"):
        ivar = 1.0 / max(rms_map[band] ** 2, 1e-12)
        num += sub_maps[band] * ivar
        den += ivar
    stack = (num / den).astype(np.float32)
    stack_rms = float(np.sqrt(1.0 / np.mean(den)))
    return stack, stack_rms


def mjysr_to_ab_mag(flux_mjysr: float, flux_err_mjysr: float, scale_arcsec: float):
    """Convert integrated MJy/sr pixel sum to total Jy and AB magnitude."""
    sr_per_px = (scale_arcsec / 206264.80624709636) ** 2
    flux_jy = flux_mjysr * 1e6 * sr_per_px
    err_jy = flux_err_mjysr * 1e6 * sr_per_px
    if flux_jy <= 0:
        return np.nan, np.nan, 0.0
    snr = flux_jy / err_jy if err_jy > 0 else np.nan
    mag_ab = -2.5 * np.log10(flux_jy / 3631.0)
    mag_err = (2.5 / np.log(10.0)) * (err_jy / flux_jy) if err_jy > 0 else np.nan
    return float(mag_ab), float(mag_err), float(snr)


def export_ds9_regions(df: pd.DataFrame, reg_path: str, scale_arcsec: float):
    """Write color-coded FK5 DS9 / Aladin .reg file."""
    color_map = {
        "embedded_protostar": "magenta",
        "red_ir_galaxy": "yellow",
        "candidate_galaxy": "green",
        "field_star": "cyan",
    }
    lines = [
        "# Region file format: DS9 version 4.1",
        "global font=\"helvetica 10 bold\" select=1 highlite=1 dash=0 fixed=0 edit=1 move=1 delete=1 include=1 source=1",
        "fk5",
    ]
    for _, row in df.iterrows():
        cls = row["classification"]
        color = color_map.get(cls, "white")
        ra, dec = row["ra_deg"], row["dec_deg"]
        a_arcsec = max(0.35, row["semimajor_px"] * scale_arcsec * 2.5)
        b_arcsec = max(0.35, row["semiminor_px"] * scale_arcsec * 2.5)
        pa = row["orientation_deg"]
        mag_str = f"{row['F213_ab_mag']:.2f}" if np.isfinite(row["F213_ab_mag"]) else "n/a"
        label = f"ID={int(row['id'])} [{cls}] F213={mag_str}"
        lines.append(
            f'ellipse({ra:.7f},{dec:.7f},{a_arcsec:.3f}",{b_arcsec:.3f}",{pa:.1f}) '
            f'# color={color} text={{{label}}}'
        )
    with open(reg_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def run_mock_pipeline(cfg: dict):
    os.makedirs(cfg["output_dir"], exist_ok=True)
    wcs = build_synthetic_wcs(
        cfg["target_ra_deg"],
        cfg["target_dec_deg"],
        cfg["cutout_size_px"],
        cfg["pixel_scale_arcsec"],
    )
    layers = generate_mock_datacube(cfg)

    # Background subtraction per band
    sub_maps, rms_map = {}, {}
    for band, arr in layers.items():
        sub_maps[band], rms_map[band] = subtract_background(
            arr, cfg["bkg_box_size"], cfg["bkg_filter_size"]
        )

    # Inverse-variance detection stack (F184 + F213)
    det_stack, det_rms = build_inverse_variance_stack(sub_maps, rms_map)
    kernel = Gaussian2DKernel(cfg["smooth_fwhm_px"] / 2.354820045)
    convolved = convolve(det_stack, kernel, normalize_kernel=True)

    segm = detect_sources(
        convolved,
        threshold=cfg["detect_snr_threshold"] * det_rms,
        npixels=cfg["detect_npixels"],
    )
    segm_deblend = deblend_sources(
        convolved,
        segm,
        npixels=cfg["detect_npixels"],
        nlevels=cfg["deblend_nlevels"],
        contrast=cfg["deblend_contrast"],
        progress_bar=False,
    )

    # Morphology on stack + forced Kron photometry across all 5 bands
    base_cat = SourceCatalog(det_stack, segm_deblend, wcs=wcs, error=np.full_like(det_stack, det_rms))
    band_cats = {
        band: SourceCatalog(
            sub_maps[band],
            segm_deblend,
            wcs=wcs,
            error=np.full_like(sub_maps[band], rms_map[band]),
        )
        for band in layers
    }

    records = []
    for i in range(len(base_cat)):
        src = base_cat[i]
        sky = wcs.pixel_to_world(src.xcentroid, src.ycentroid)
        row = {
            "id": int(src.label),
            "x_px": float(src.xcentroid),
            "y_px": float(src.ycentroid),
            "ra_deg": float(sky.ra.deg),
            "dec_deg": float(sky.dec.deg),
            "fwhm_px": float(src.fwhm.value),
            "ellipticity": float(src.ellipticity.value),
            "semimajor_px": float(src.semimajor_sigma.value),
            "semiminor_px": float(src.semiminor_sigma.value),
            "orientation_deg": float(src.orientation.value),
        }
        for band, bcat in band_cats.items():
            bsrc = bcat[i]
            mag, merr, snr = mjysr_to_ab_mag(
                float(bsrc.kron_flux), float(bsrc.kron_fluxerr), cfg["pixel_scale_arcsec"]
            )
            row[f"{band}_ab_mag"] = mag
            row[f"{band}_ab_err"] = merr
            row[f"{band}_snr"] = snr

        # Color indices & classification
        f106_mag, f213_mag, jwst_mag = row["F106_ab_mag"], row["F213_ab_mag"], row["JWST_ab_mag"]
        f106_snr = row["F106_snr"]
        color_106_213 = (f106_mag - f213_mag) if (np.isfinite(f106_mag) and np.isfinite(f213_mag)) else np.nan
        color_213_jwst = (f213_mag - jwst_mag) if (np.isfinite(f213_mag) and np.isfinite(jwst_mag)) else np.nan
        row["color_F106_minus_F213"] = color_106_213
        row["color_F213_minus_JWST"] = color_213_jwst

        is_extended = (row["fwhm_px"] >= cfg["galaxy_min_fwhm_px"]) or (
            row["ellipticity"] >= cfg["galaxy_min_ellip"] and row["fwhm_px"] >= 1.95
        )
        is_embedded = (
            (not np.isfinite(f106_mag))
            or (f106_snr <= cfg["embedded_f106_max_snr"])
            or (np.isfinite(color_106_213) and color_106_213 >= cfg["embedded_f106_f213_min_mag"])
        )

        if is_extended and np.isfinite(color_213_jwst) and color_213_jwst >= 0.6:
            row["classification"] = "red_ir_galaxy"
        elif is_extended:
            row["classification"] = "candidate_galaxy"
        elif is_embedded:
            row["classification"] = "embedded_protostar"
        else:
            row["classification"] = "field_star"

        records.append(row)

    df = pd.DataFrame(records)

    # 1. Save Multi-Extension FITS Cube
    fits_path = os.path.join(cfg["output_dir"], "mock_pixel_586797_aligned.fits")
    hdr = wcs.to_header()
    hdul = fits.HDUList([fits.PrimaryHDU(header=hdr)])
    for name in ["F106", "F184", "F213", "HST", "JWST"]:
        hdul.append(fits.ImageHDU(data=layers[name], header=hdr, name=name))
    hdul.append(fits.ImageHDU(data=det_stack, header=hdr, name="STACK_F184_F213"))
    hdul.writeto(fits_path, overwrite=True)

    # 2. Save CSV Catalog
    csv_path = os.path.join(cfg["output_dir"], "mock_pixel_586797_catalog.csv")
    df.to_csv(csv_path, index=False)

    # 3. Save DS9 / Aladin .reg File
    reg_path = os.path.join(cfg["output_dir"], "mock_pixel_586797_sources.reg")
    export_ds9_regions(df, reg_path, cfg["pixel_scale_arcsec"])

    # 4. Save 4-Panel Verification Composite PNG
    png_path = os.path.join(cfg["output_dir"], "mock_pixel_586797_composite.png")
    fig, axes = plt.subplots(2, 2, figsize=(11, 10), dpi=150)

    panels = [
        (axes[0, 0], layers["F106"], "Roman F106 (1.06 um) - Embedded Stars Vanish"),
        (axes[0, 1], layers["F213"], "Roman F213 (2.13 um) - Embedded Stars Blaze"),
        (axes[1, 0], det_stack, "Bg-Subtracted F184+F213 Stack + Classifications"),
    ]
    for ax, img, title in panels:
        norm = simple_norm(img, "asinh", percent=99.2)
        ax.imshow(img, origin="lower", cmap="inferno", norm=norm)
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.set_xlabel("X (px)")
        ax.set_ylabel("Y (px)")

    # Overlay classified detections on bottom-left panel
    marker_styles = {
        "embedded_protostar": ("magenta", "o", "Embedded Protostar"),
        "red_ir_galaxy": ("yellow", "s", "Red IR Galaxy"),
        "candidate_galaxy": ("lime", "s", "Candidate Galaxy"),
        "field_star": ("cyan", "^", "Field Star"),
    }
    for cls, (col, mk, lbl) in marker_styles.items():
        sub = df[df["classification"] == cls]
        if len(sub) > 0:
            axes[1, 0].scatter(
                sub["x_px"],
                sub["y_px"],
                s=110,
                facecolors="none",
                edgecolors=col,
                marker=mk,
                linewidths=1.5,
                label=f"{lbl} ({len(sub)})",
            )
    axes[1, 0].legend(loc="upper right", fontsize=8, framealpha=0.85)

    # Bottom-right: 3-Band RGB (R=JWST/F213, G=F184, B=F106)
    r_ch = np.clip(sub_maps["JWST"], 0, None)
    g_ch = np.clip(sub_maps["F184"], 0, None)
    b_ch = np.clip(sub_maps["F106"], 0, None)
    rgb = make_lupton_rgb(r_ch, g_ch, b_ch, Q=8, stretch=0.45)
    axes[1, 1].imshow(rgb, origin="lower")
    axes[1, 1].set_title("Multi-Band RGB (R=JWST, G=F184, B=F106)", fontsize=10, fontweight="bold")
    axes[1, 1].set_xlabel("X (px)")
    axes[1, 1].set_ylabel("Y (px)")

    plt.suptitle(
        "Mock Verification: Carina Nebula / Gum 31 Pixel #586797 (31396, 13917)",
        fontsize=12,
        fontweight="bold",
    )
    plt.tight_layout()
    plt.savefig(png_path)
    plt.close(fig)

    print(f"Detected {len(df)} synthetic sources:")
    print(df[["id", "classification", "fwhm_px", "F106_ab_mag", "F213_ab_mag", "color_F106_minus_F213"]].to_string(index=False))
    print(f"\nSaved outputs to: {cfg['output_dir']}/")


if __name__ == "__main__":
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        run_mock_pipeline(MOCK_CONFIG)


