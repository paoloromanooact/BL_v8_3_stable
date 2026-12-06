"""Audit activity support using the response-free BQ design."""
from sharpbl.bq_design import design_frame

d = design_frame()
q25, q75 = d.A_monthly.quantile([.25, .75])
print(f"Pooled activity P25={q25:.6f}, P75={q75:.6f}")
d["low"] = d.A_monthly <= q25
d["high"] = d.A_monthly >= q75
d["low_rotation"] = d.CR.where(d.low)
d["high_rotation"] = d.CR.where(d.high)
table = d.groupby(["cyc", "hemisphere"]).agg(
    HARP=("HARPNUM", "size"), families=("family_id", "nunique"),
    low=("low", "sum"), high=("high", "sum"),
    low_CR=("low_rotation", "nunique"), high_CR=("high_rotation", "nunique"),
)
table["activity_p25"] = d.groupby(["cyc","hemisphere"]).A_monthly.quantile(.25)
table["activity_p75"] = d.groupby(["cyc","hemisphere"]).A_monthly.quantile(.75)
print(table.to_string(float_format=lambda x: f"{x:.3f}"))
