
import warnings
import numpy as np
import pandas as pd
import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.gaia import Gaia

warnings.filterwarnings("ignore")
Gaia.MAIN_GAIA_TABLE = "gaiadr3.gaia_source"

df = pd.read_csv(r"roman_pixel_586797_outputs\pixel_586797_source_catalog.csv")
df["color_f106_f213"] = df["f106_ab_mag"] - df["f213_ab_mag"]

# Prioritize F106 dropouts first, then the reddest measured (F106 - F213) sources
dropouts = df[df["f106_ab_mag"].isna() & df["f213_ab_mag"].notna()].sort_values("f213_ab_mag")
reddest = df.dropna(subset=["color_f106_f213"]).sort_values("color_f106_f213", ascending=False)
targets = pd.concat([dropouts, reddest], ignore_index=True).head(10)

print("\n=== ESA GAIA DR3 CROSS-MATCH (1.5\" RADIUS — 10 REDDEST / F106 DROPOUTS) ===")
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
                f"MATCH (sep={sep_arcsec:.2f}\") Gaia DR3 {g0.get('source_id')} | "
                f"G={g0.get('phot_g_mean_mag', float('nan')):.2f} | Plx={plx:.3f} mas (~{dist_ly:,.0f} ly)"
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
