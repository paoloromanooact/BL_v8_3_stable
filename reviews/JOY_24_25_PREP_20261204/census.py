"""Count the BQ design under the historical Q1 phase windows without loading tilt."""
from sharpbl.bq_design import design_frame
from sharpbl.run_p2 import T_MIN
import pandas as pd

design = design_frame()
dates = pd.to_datetime(design["T_REC"], format="%Y.%m.%d_%H:%M:%S_TAI")
minimum = design["cyc"].map(T_MIN)
phase = (dates - minimum).dt.days / (365.25 * 11)
phase_first_24 = phase[design["cyc"] == 24].min()
phase_last_25 = phase[design["cyc"] == 25].max()
print(f"first_24={phase_first_24:.8f} last_25={phase_last_25:.8f}")
windows = {
    "BQ_all": design,
    "Q1_T2": design[(design["cyc"] == 25) | (phase <= phase_last_25)],
    "Q1_symmetric": design[phase.between(phase_first_24, phase_last_25)],
}
for label, sample in windows.items():
    by_cell = sample.groupby(["cyc", "hemisphere"], sort=False)
    print(f"\n{label}: {len(sample)} HARP, {sample['family_id'].nunique()} families")
    print(by_cell.agg(HARP=("HARPNUM", "size"), CR=("CR", "nunique")).sort_index().to_string())
