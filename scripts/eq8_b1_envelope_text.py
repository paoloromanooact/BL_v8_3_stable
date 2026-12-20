"""Equation (8), step B1: C2 summary with the noise-grid envelope read from the protocol text (rev. 3), not from the
frozen code (deviation docs/EQ8_B1_DEVIAZIONE_INVOLUCRO_20261220.md).

The frozen summarize() in scripts/eq8_b1_mwo.py takes, for each coordinate, the minimum of the 2.5 % quantiles and the
maximum of the 97.5 % quantiles over all nodes. The protocol text (rev. 3, section 3) takes the 2.5 % quantile of the
lowest node and the 97.5 % quantile of the highest node. Here the lowest/highest node of a coordinate is the node with
the smallest/largest centre in that coordinate (full-precision float64 medians; ties go to the smaller node index,
which is what min()/max() over ascending keys return). Only the two envelope lines change; everything else is the
frozen code, executed from its source after the hash check against the freeze receipt.

Run from the repository root: .venv/bin/python -B scripts/eq8_b1_envelope_text.py
Writes results/EQ8_B1_MWO/SUMMARY_B1_C2_ENVELOPE_TEXT.json and leaves SUMMARY_B1_C2.json untouched.
"""
import hashlib
import inspect
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "EQ8_B1_MWO"
FROZEN = ROOT / "scripts" / "eq8_b1_mwo.py"

receipt = json.loads((OUT / "FREEZE_B1.json").read_text())
if hashlib.sha256(FROZEN.read_bytes()).hexdigest() != receipt["sha256"]["scripts/eq8_b1_mwo.py"]:
    sys.exit("scripts/eq8_b1_mwo.py differs from the freeze receipt")

sys.path.insert(0, str(ROOT / "scripts"))
import eq8_b1_mwo as M  # noqa: E402

OLD_LO = 'lo = np.array([min(np.nanquantile(a[:, i], 0.025, method="lower") for a in allst.values()) for i in range(2)])'
OLD_HI = 'hi = np.array([max(np.nanquantile(a[:, i], 0.975, method="higher") for a in allst.values()) for i in range(2)])'
NEW_LO = ('lo = np.array([np.nanquantile(allst[min(sorted(centre), key=lambda k: centre[k][i])][:, i], 0.025, '
          'method="lower") for i in range(2)])')
NEW_HI = ('hi = np.array([np.nanquantile(allst[max(sorted(centre), key=lambda k: centre[k][i])][:, i], 0.975, '
          'method="higher") for i in range(2)])')

src = inspect.getsource(M.summarize)
if src.count(OLD_LO) != 1 or src.count(OLD_HI) != 1:
    sys.exit("envelope lines not found exactly once in the frozen summarize()")
src = src.replace(OLD_LO, NEW_LO).replace(OLD_HI, NEW_HI)
src = src.replace('def summarize(', 'def summarize_text(').replace('f"SUMMARY_B1_{level}.json"', 'f"SUMMARY_B1_{level}_ENVELOPE_TEXT.json"')
exec(compile(src, str(FROZEN), "exec"), M.__dict__)

M.summarize_text(OUT, "C2")
res = json.loads((OUT / "SUMMARY_B1_C2_ENVELOPE_TEXT.json").read_text())   # string keys, as deposited
dep = json.loads((OUT / "SUMMARY_B1_C2.json").read_text())
print("envelope text:", res["envelope"])
print("envelope code:", dep["envelope"])
for s in dep["table"]:
    a, b = res["table"][s], dep["table"][s]
    diff = {k: (a[k], b[k]) for k in b if k not in ("n", "coverage_among_published") and a[k] != b[k]}
    if diff:
        n = b["n"]
        print("slot", s, {k: (round((v[0][0] if isinstance(v[0], list) else v[0]) * n),
                              round((v[1][0] if isinstance(v[1], list) else v[1]) * n)) for k, v in diff.items()})
print("O1 pass", res["O1"]["pass"], "| O2 pass", res["O2"]["pass_"], "| O3 passing",
      [k for k, v in res["O3"].items() if v["pass_"]], "| form 2 claimable", res["form2_specificity"]["claimable"],
      "| fit_access", res["fit_access"])
