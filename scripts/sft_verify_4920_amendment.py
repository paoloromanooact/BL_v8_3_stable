"""SFT verification, execution amendment for pair 4920 only (docs/AMENDMENT_SFT_VERIFY_4920.md; draft
docs/AMENDMENT_SFT_VERIFY_4920_DRAFT.md): the pair is computed with Codex's serial variant of the frozen runner (one model in
memory at a time, numerically identical on synthetic pairs), then the verification META is reassembled with the frozen
`assemble` (48/48). The frozen code, the register receipt and the 47 saved pairs are not changed.

Gates, before anything is computed: amendment text and receipt frozen (text SHA, patch SHA, serial-module SHA, approval, full
freeze commit ancestor of HEAD, clean tracked tree); the serial module equals the frozen runner with the patch applied
(byte for byte); same configuration hash; the frozen preflight passes (code, receipt, sample, provenance of the 47 pairs);
pair 4920 not saved yet and the only missing pair. Provenance: the 4920 record carries ident = verification identity +
amendment_4920 (the SHA-256 above); META carries the same block.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/sft_verify_4920_amendment.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/sft_verify_4920_amendment.py --run      # after the freeze, via its launcher
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "python")]
import sft_observed_dev_run as O  # noqa: E402  (frozen runner, unchanged)
import sft_observed_verify_run as V  # noqa: E402

HARP = 4920
TEXT = ROOT / "docs/AMENDMENT_SFT_VERIFY_4920.md"
FREEZE = ROOT / "docs/AMENDMENT_SFT_VERIFY_4920_FREEZE.json"
SERIAL_DIR = ROOT / "reviews/SFT_4920_SERIAL_20261209"
PATCH = SERIAL_DIR / "4920_serial.patch"
SERIAL = ROOT / "scripts/sft_observed_dev_run_serial4920.py"     # in scripts/: ROOT and paths resolve as for the frozen runner
REGISTER = ROOT / "docs/SFT_OBSERVED_CHOICE_REGISTER.md"
RECEIPT = ROOT / "docs/SFT_OBSERVED_CHOICE_REGISTER_FREEZE.json"
DEV_META = Path("/home/gianluca/BL_wt_sft/reviews/SFT_DEV_RUN_20261201/META.json")
OUT = ROOT / "reviews/SFT_VERIFY_RUN_20261207"
DIAG = ROOT / "reviews/SFT_VERIFY_4920_DIAGNOSI"              # where a failed 4920 record is kept apart (the 47 stay as they are)
ALLOWED = {"ok", "not_evaluable", "balance_unavailable", "deposition_out_of_range"}   # the statuses BT accepts (bt_hmi_verify)


def classify_4920(rec):
    """Fixed before the run (amendment §5). 'eseguita': the record has the three field types, each with a status that BT
    accepts (also not_evaluable etc., counted by BT exactly as for the other 47 pairs) -> 48/48 and BT. Otherwise
    'tecnica' (a type missing or a status outside the allowed set) -> no 48/48, no BT, record kept apart. Only the
    'kind' and 'status' fields are read."""
    st = {r.get("kind"): r.get("status") for r in rec.get("main", [])}
    ok = set(st) == set(O.KINDS) and set(st.values()) <= ALLOWED
    return ("eseguita" if ok else "tecnica"), st


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)


def serial_matches_patch():
    """The serial module is the frozen runner with the patch applied (GNU patch on a temporary copy)."""
    with tempfile.TemporaryDirectory() as td:
        dst = Path(td) / "patched.py"
        r = subprocess.run(["patch", "-s", "-o", str(dst), str(ROOT / "scripts/sft_observed_dev_run.py"), str(PATCH)],
                           capture_output=True, text=True)
        return r.returncode == 0 and dst.read_bytes() == SERIAL.read_bytes()


def load_serial():
    spec = importlib.util.spec_from_file_location("sft_observed_dev_run_serial4920", SERIAL)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def gate_issues(receipt=FREEZE, text=TEXT, check_git=True):
    if not (Path(receipt).exists() and Path(text).exists()):
        return ["amendment not frozen (text or receipt missing)"]
    fz = json.loads(Path(receipt).read_text())
    need = ("sha256", "patch_sha256", "serial_sha256", "script_sha256", "approval", "freeze_commit")
    iss = [f"receipt field missing: {k}" for k in need if k not in fz]
    if iss:
        return iss
    for k, p in (("sha256", text), ("patch_sha256", PATCH), ("serial_sha256", SERIAL), ("script_sha256", Path(__file__))):
        if fz[k] != sha(p):
            iss.append(f"{Path(p).name} differs from the receipt")
    if not str(fz["approval"]).strip():
        iss.append("approval missing")
    if check_git:
        fc = str(fz["freeze_commit"])
        if not (len(fc) == 40 and all(ch in "0123456789abcdef" for ch in fc)):
            return iss + ["freeze_commit is not a full SHA"]
        anc = git("merge-base", "--is-ancestor", fc, "HEAD").returncode == 0
        blob = subprocess.run(["git", "show", f"{fc}:{Path(text).relative_to(ROOT)}"], cwd=ROOT, capture_output=True)
        if not (anc and blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == fz["sha256"]):
            iss.append("freeze commit missing, not an ancestor, or without the amendment text")
        st = git("status", "--porcelain", "--untracked-files=no")
        if st.returncode != 0 or st.stdout.strip():
            iss.append("tracked tree not clean or git status failed")
    return iss


def technical_issues(S):
    iss = []
    if not serial_matches_patch():
        iss.append("serial module is not the frozen runner + patch")
    if S.config(O.P.TRANSPORTS, O.KINDS, ())[1] != O.config(O.P.TRANSPORTS, O.KINDS, ())[1]:
        iss.append("configuration hash differs")
    return iss


def run():
    iss = gate_issues()
    S = load_serial()
    iss += technical_issues(S)
    if iss:
        sys.exit("refused: " + "; ".join(iss))
    rows, identity = V.preflight(REGISTER, RECEIPT, DEV_META, OUT)            # frozen checks, 47 pairs' provenance
    frame = pd.DataFrame(rows)
    frame["HARPNUM"] = frame.HARPNUM.astype(int)
    saved = {int(p.stem) for p in (OUT / "PAIRS").glob("*.json")}
    missing = sorted(set(frame.HARPNUM) - saved)
    if missing != [HARP]:
        sys.exit(f"refused: missing pairs are {missing}, expected [{HARP}] only")
    fz = json.loads(FREEZE.read_text())
    amend = dict(text_sha256=fz["sha256"], patch_sha256=fz["patch_sha256"], serial_sha256=fz["serial_sha256"],
                 script_sha256=fz["script_sha256"], freeze_commit=fz["freeze_commit"])
    cfg, cfg_hash = O.config(O.P.TRANSPORTS, O.KINDS, ())
    row = frame[frame.HARPNUM == HARP].iloc[0]
    pair = OUT / "PAIRS" / f"{HARP}.json"
    try:
        S.pair_job(row.to_dict(), O.FITS, OUT, cfg_hash, O.P.TRANSPORTS, O.KINDS, (), dict(identity, amendment_4920=amend),
                   O.pair_inputs(row, O.FITS))
        cls, st = classify_4920(json.loads(pair.read_text())) if pair.exists() else ("tecnica", {"error": "no record saved"})
    except Exception as exc:                                       # a crash is a technical failure, recorded
        cls, st = "tecnica", {"error": f"{type(exc).__name__}: {exc}"}
    if cls != "eseguita":
        DIAG.mkdir(parents=True, exist_ok=True)
        if pair.exists():
            pair.rename(DIAG / pair.name)                          # the 47 and the verification META stay untouched
        (DIAG / "ESITO_TECNICO.json").write_text(json.dumps(dict(classification=cls, statuses=st), indent=1) + "\n")
        print(json.dumps({"amendment_4920": "tecnica", "statuses": st}))
        return 4
    meta = O.assemble(OUT, frame, cfg, cfg_hash, dict(identity, amendment_4920=dict(amend, classification=cls, statuses=st)))
    print(json.dumps({k: meta[k] for k in ("status", "pairs_done", "pairs_missing")}))
    return 0 if meta["status"] == "complete" else 3


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    ok("patch SHA is the one recorded by Codex", sha(PATCH).startswith("51c6ac786c07d220"), sha(PATCH)[:16])
    ok("serial module = frozen runner + patch (byte for byte)", serial_matches_patch())
    S = load_serial()
    ok("same configuration hash", not technical_issues(S))
    ok("gate refuses before the freeze", gate_issues(receipt=ROOT / "none.json", check_git=False) == ["amendment not frozen (text or receipt missing)"])
    rows, identity = V.preflight(REGISTER, RECEIPT, DEV_META, OUT)
    saved = {int(p.stem) for p in (OUT / "PAIRS").glob("*.json")}
    ok("frozen preflight passes; the only missing pair is 4920", sorted({int(r["HARPNUM"]) for r in rows} - saved) == [HARP], len(saved))
    ok("4920 would carry its own provenance (ident differs from the 47)", dict(identity, amendment_4920={}) != identity)
    mk = lambda pairs: dict(main=[dict(kind=k, status=v) for k, v in pairs])
    ok("classification: all types with allowed statuses -> eseguita (also not_evaluable)",
       classify_4920(mk([("raw", "ok"), ("p1_source", "not_evaluable"), ("balanced", "balance_unavailable")]))[0] == "eseguita")
    ok("classification: missing type or unknown status -> tecnica",
       classify_4920(mk([("raw", "ok"), ("p1_source", "ok")]))[0] == "tecnica"
       and classify_4920(mk([("raw", "grid_misaligned"), ("p1_source", "ok"), ("balanced", "ok")]))[0] == "tecnica")
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--run", action="store_true")
    a = ap.parse_args()
    sys.exit(0 if selftest() else 1) if a.selftest else sys.exit(run())
