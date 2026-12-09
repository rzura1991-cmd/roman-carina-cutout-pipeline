import warnings
import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import astropy.units as u
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
from astropy.visualization import ZScaleInterval, ImageNormalize, AsinhStretch
from astroquery.ipac.irsa import Irsa

warnings.filterwarnings("ignore")
Irsa.ROW_LIMIT = 5

target_ids = [40, 36, 48, 11, 15, 13, 4, 37]
out_dir = r"roman_pixel_586797_outputs"

# 1. Load catalog & F213 cutout
df = pd.read_csv(rf"{out_dir}\pixel_586797_source_catalog.csv")
df["color_f106_f213"] = df["f106_ab_mag"] - df["f213_ab_mag"]
sub = df[df["id"].isin(target_ids)].copy()
sub["order"] = sub["id"].apply(lambda x: target_ids.index(int(x)))
sub = sub.sort_values("order").drop(columns=["order"])

with fits.open(rf"{out_dir}\pixel_586797_multi_obs_aligned.fits") as hdul:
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

    # Check Spitzer GLIMPSE (3.6, 4.5, 5.8, 8.0 um)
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

    # Check AllWISE (W1=3.4 um, W2=4.6 um, W3=12 um)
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
summary_df.to_csv(rf"{out_dir}\pixel_586797_gaia_unseen_summary.csv", index=False)

# 3. Generate Publication-Style Finder Chart on Roman F213 (2.13 um)
fig = plt.figure(figsize=(8.5, 8.0), dpi=300)
ax = fig.add_subplot(111, projection=f213_wcs)

vmin, vmax = ZScaleInterval(contrast=0.22).get_limits(np.nan_to_num(f213_data, nan=np.nanmedian(f213_data)))
norm = ImageNormalize(vmin=vmin, vmax=vmax, stretch=AsinhStretch(a=0.08))
im = ax.imshow(f213_data, origin="lower", cmap="magma", norm=norm)
# Custom (dx, dy) pixel label offsets so crowded cluster sources (#36, #37, #11) never overlap
label_offsets = {
    40: (0.0, 10.5),
    13: (0.0, 10.5),
    15: (0.0, 10.5),
    48: (0.0, 10.5),
    4:  (0.0, 10.5),
    37: (2.0, 12.0),     # Above cluster
    36: (34.0, -3.0),    # Right of cluster
    11: (-30.0, -14.5),  # Below-left of cluster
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

# Add 2 arcsec scalebar (~18.18 pixels at 0.11"/px)
scale_px = 2.0 / 0.11
ax.plot([14, 14 + scale_px], [16, 16], color="white", lw=2.5)
ax.text(14 + scale_px / 2.0, 20, '2.0" (~5,300 AU at Gum 31)', color="white", fontsize=8.5, fontweight="bold", ha="center")

# Legend & axes styling
from matplotlib.lines import Line2D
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

finder_path = rf"{out_dir}\pixel_586797_gaia_unseen_finder.png"
plt.tight_layout()
plt.savefig(finder_path, dpi=300)
print(f"\nSaved publication finder chart to: {finder_path}")
print(f"Saved clean summary CSV to:        {out_dir}\\pixel_586797_gaia_unseen_summary.csv")
