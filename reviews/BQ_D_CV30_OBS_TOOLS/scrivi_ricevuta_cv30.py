"""Freeze receipt of the observed D3 - D1 comparison with 30 blocks (docs/PROTOCOL_BQ_D_CV30.md), written AFTER the freeze
commit of the text. It does not read any tilt.

Checks before writing: the power recount is complete (RICONTEGGIO.json with 800 replicates and a candidate threshold), the
threshold passed with --T equals the recount, the frozen text states it as "Soglia T = <value> nat" (Italian decimal comma),
the runner selftest passes. Then it fingerprints the text, every repository module the runner loads before its gate (plus the
lazy observed reader), the data inputs (P1 catalogue, SILSO), the seed base, T, the approval and the freeze commit, and checks
the runner's own gate on the new receipt (git checks off here; the runner repeats them at run time).

    .venv/bin/python reviews/BQ_D_CV30_OBS_TOOLS/scrivi_ricevuta_cv30.py --T 3.0 --freeze-commit <40 hex> \
        --approval "Gianluca, chat del 10 dicembre 2026: ..."
    .venv/bin/python reviews/BQ_D_CV30_OBS_TOOLS/scrivi_ricevuta_cv30.py --selftest
"""
import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "python")]
import bq_d_cv30_observed as O  # noqa: E402

RECOUNT = ROOT / "reviews/BQ_D_CV30_POWER_20261209/RICONTEGGIO.json"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def t_label(T):
    return f"Soglia T = {T:.1f}".replace(".", ",") + " nat"


def build(T, freeze_commit, approval, text=O.TEXT, recount=RECOUNT):
    issues = []
    try:
        rc = json.loads(Path(recount).read_text())
    except Exception as e:  # noqa: BLE001
        return None, [f"recount unreadable ({e})"]
    if any(v for v in rc.get("repliche_mancanti", {"x": 1}).values()):
        issues.append("power recount incomplete (missing replicates)")
    if rc.get("soglia_T_candidata") is None or abs(float(rc["soglia_T_candidata"]) - T) > 1e-12:
        issues.append(f"T = {T} differs from the recount ({rc.get('soglia_T_candidata')})")
    if not Path(text).is_file() or t_label(T) not in Path(text).read_text():
        issues.append(f"frozen text missing or without '{t_label(T)}'")
    if not (len(freeze_commit) == 40 and all(c in "0123456789abcdef" for c in freeze_commit)):
        issues.append("freeze commit is not a full SHA")
    if not approval.strip():
        issues.append("approval missing")
    if issues:
        return None, issues
    rec = dict(sha256=sha(text), freeze_commit=freeze_commit,
               code_sha256={m: sha(ROOT / m) for m in O.local_modules()},
               inputs_sha256={f: sha(ROOT / f) for f in O.INPUTS}, seed_base=O.SEED_JOBS, threshold_T=float(T),
               approval=approval, recount_sha256=sha(recount),
               not_blind="Noti i fit L1 osservati di BQ-D, R1/R2, A3 a dieci blocchi, le potenze a 5 e 30 blocchi e gli esiti "
                         "tecnici dei collaudi B4 (solo sintetici); nessun punteggio osservato fuori campione (testo, intestazione).")
    return rec, []


def write(T, freeze_commit, approval):
    if O.FREEZE.exists():
        sys.exit("refused: the receipt already exists")
    if not O.selftest():
        sys.exit("refused: runner selftest failed")
    rec, issues = build(T, freeze_commit, approval)
    if issues:
        sys.exit("refused: " + "; ".join(issues))
    O.FREEZE.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    left = O.gate_issues(check_git=False)
    print("receipt written:", O.FREEZE.relative_to(ROOT), "| gate issues with git checks off:", left)
    return not left


def selftest():
    ok_all = []
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        txt, rcf, out = td / "t.md", td / "r.json", td / "f.json"
        txt.write_text("... " + t_label(3.0) + " ...")
        rcf.write_text(json.dumps({"repliche_mancanti": {"0": 0, "1": 0, "2": 0, "3": 0}, "soglia_T_candidata": 3.0}))
        rec, iss = build(3.0, "a" * 40, "test", text=txt, recount=rcf)
        out.write_text(json.dumps(rec))
        g = O.gate_issues(receipt=out, text=txt, check_git=False)
        ok_all.append(not iss and g == [])
        print(f"[{'OK' if ok_all[-1] else 'FALLITO'}] complete recount, matching T and text -> receipt accepted by the runner gate", g)
        _, iss = build(3.5, "a" * 40, "test", text=txt, recount=rcf)
        ok_all.append(any("differs from the recount" in i for i in iss))
        print(f"[{'OK' if ok_all[-1] else 'FALLITO'}] T different from the recount -> refused")
        rcf.write_text(json.dumps({"repliche_mancanti": {"0": 0, "1": 0, "2": 0, "3": 100}, "soglia_T_candidata": None}))
        _, iss = build(3.0, "a" * 40, "test", text=txt, recount=rcf)
        ok_all.append(any("incomplete" in i for i in iss))
        print(f"[{'OK' if ok_all[-1] else 'FALLITO'}] incomplete recount -> refused")
        rcf.write_text(json.dumps({"repliche_mancanti": {"0": 0, "1": 0, "2": 0, "3": 0}, "soglia_T_candidata": 3.0}))
        txt.write_text("no threshold here")
        _, iss = build(3.0, "a" * 40, "test", text=txt, recount=rcf)
        ok_all.append(any("frozen text" in i for i in iss))
        print(f"[{'OK' if ok_all[-1] else 'FALLITO'}] text without the threshold -> refused")
        _, iss = build(3.0, "short", "", text=txt, recount=rcf)
        ok_all.append(any("full SHA" in i for i in iss) and any("approval" in i for i in iss))
        print(f"[{'OK' if ok_all[-1] else 'FALLITO'}] short commit and empty approval -> refused")
    print(f"selftest: {sum(ok_all)}/{len(ok_all)}")
    return all(ok_all)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--T", type=float)
    ap.add_argument("--freeze-commit")
    ap.add_argument("--approval", default="")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.T is None or not a.freeze_commit:
        sys.exit("--T and --freeze-commit required")
    sys.exit(0 if write(a.T, a.freeze_commit, a.approval) else 1)
