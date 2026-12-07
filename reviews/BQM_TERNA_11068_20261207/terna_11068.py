"""BQ-M, first common-measurement test on the triple NOAA 11068 (2010-05-08): MWO tilt with the MWO pilot code
(scripts/mwo_pilot_tilt.measure, unchanged) on the FITS extracted by Codex, compared with the HMI and MDI tilts already
measured in the MDI-HMI second sample (results/MDI_HMI_SECOND_SAMPLE/run_be1b49e, slot 12, HARP 12, TARP 13402).
Descriptive, one case. The DPD has no row for this NOAA and day: the MWO window is centred on the HMI region centre."""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "python")]
import mwo_pilot_tilt as M  # noqa: E402

FITS = ROOT / "reviews/CODEX_TMP_20261207_bqm_matching/m100508_1659_0fe1.fits"
h, B = M.MP.parse_fits_bytes(FITS.read_bytes())
ot = M.obs_time(h, FITS.name, 2010)
good, dcen, db0 = M.ephemeris_ok(h, ot)
p = pd.read_csv(ROOT / "results/MDI_HMI_SECOND_SAMPLE/run_be1b49e/PAIR_ROWS.csv")
b = p[(p.TARPNUM == 13402) & (p.comparison == "B")].iloc[0]
m = M.measure(h, B, float(b.ref_lat_mean_deg), float(b.ref_lon_mean_deg))
ax = lambda d: (d + 90.0) % 180.0 - 90.0  # noqa: E731
out = dict(noaa=11068, mwo_time_utc=ot.isoformat(), ephemeris_ok=good, dcenlon=dcen, db0=db0,
           hmi=dict(record="12|2010.05.08_16:00:00_TAI", tilt_deg=float(b.ref_tilt_deg), phi_mx=float(b.ref_phi_mx), lat=float(b.ref_lat_mean_deg)),
           mdi=dict(record="13402|2010.05.08_16:00:00_TAI", tilt_deg=float(b.cand_tilt_deg), phi_mx=float(b.cand_phi_mx)),
           mwo=m)
if m["status"] == "ok":
    flux = m["flux_pos_mx"] + m["flux_neg_mx"]
    out.update(d_ax_mwo_hmi=ax(m["tilt_deg"] - b.ref_tilt_deg), d_ax_mwo_mdi=ax(m["tilt_deg"] - b.cand_tilt_deg),
               d_ax_mdi_hmi=ax(b.cand_tilt_deg - b.ref_tilt_deg), flux_ratio_mwo_hmi=flux / b.ref_phi_mx,
               polarity_balance_mwo=m["flux_pos_mx"] / m["flux_neg_mx"])
(Path(__file__).parent / "RESULT.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
print(json.dumps({k: v for k, v in out.items() if k != "mwo"}, indent=1, default=float))
