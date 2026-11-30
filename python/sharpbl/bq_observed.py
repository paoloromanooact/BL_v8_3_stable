"""BQ-HMI observed response: freeze gate and loader (draft rev. 5.1). Nothing here is used before the freeze.

- freeze_problems(): the BQ-HMI freeze receipt (docs/PROTOCOL_BQ_HMI_FREEZE.json) must hold sha256 (protocol text),
  manifest_sha256 (META.json of the observed-input manifest), inputs_sha256 {path: sha} (P1 catalogue, SILSO),
  code_sha256 {path: sha}, freeze_commit (an ancestor of HEAD holding the protocol with the same SHA) and not_blind (non
  empty text); every listed file must still have its SHA; the tracked tree must be clean.
- observed_gamma(design): the P2 response gamma = sign(lat) * degrees(arcsin(clip(sintilt, -1, 1))) of the sample S
  with the activity, filtered exactly as sharpbl.p2f_pilot.build_design, aligned record by record with the design
  (identical HARPNUM sequence, otherwise refused). Called only after freeze_problems() returned no problem.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FREEZE = ROOT / "docs/PROTOCOL_BQ_HMI_FREEZE.json"
PROTOCOL = ROOT / "docs/PROTOCOL_BQ_HMI_DRAFT.md"
FIELDS = ("sha256", "manifest_sha256", "inputs_sha256", "code_sha256", "freeze_commit", "not_blind")


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def freeze_problems(receipt=FREEZE, protocol=PROTOCOL, manifest_meta=None, root=ROOT, check_git=True):
    if not Path(receipt).exists():
        return ["BQ-HMI freeze receipt missing"]
    fz = json.loads(Path(receipt).read_text())
    probs = [f"receipt field missing: {k}" for k in FIELDS if k not in fz]
    if probs:
        return probs
    if fz["sha256"] != _sha(protocol):
        probs.append("protocol differs from the receipt")
    if manifest_meta is None or not Path(manifest_meta).exists() or fz["manifest_sha256"] != _sha(manifest_meta):
        probs.append("observed-input manifest missing or different from the receipt")
    for group in ("inputs_sha256", "code_sha256"):
        for rel, h in fz[group].items():
            p = Path(rel) if Path(rel).is_absolute() else Path(root) / rel
            if not p.exists() or _sha(p) != h:
                probs.append(f"{group}: {rel} differs from the receipt")
    if not (isinstance(fz["not_blind"], str) and fz["not_blind"].strip()):
        probs.append("non-blindness declaration missing")
    if check_git:
        fc = str(fz["freeze_commit"])
        anc = subprocess.run(["git", "merge-base", "--is-ancestor", fc, "HEAD"], cwd=root, capture_output=True).returncode == 0
        blob = subprocess.run(["git", "show", f"{fc}:{Path(protocol).resolve().relative_to(Path(root).resolve())}"], cwd=root, capture_output=True)
        if not (anc and blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == fz["sha256"]):
            probs.append("freeze commit missing, not an ancestor of HEAD, or without this protocol")
        if subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=root, capture_output=True, text=True).stdout.strip():
            probs.append("tracked tree not clean")
    return probs


def align(design_harps, sample):
    """gamma of `sample` (columns HARPNUM, gamma) in the order of the design; refused unless the HARPNUM sequences are
    identical (same records, same order, no duplicate, no missing value)."""
    sample_harps = np.asarray(sample["HARPNUM"])
    if len(sample_harps) != len(design_harps) or not np.array_equal(sample_harps, np.asarray(design_harps)):
        raise ValueError("observed sample and design differ in records or order")
    g = np.asarray(sample["gamma"], float)
    if not np.isfinite(g).all():
        raise ValueError("non-finite observed response")
    return g


def observed_gamma(design):
    """Observed P2 response for the design records (after the freeze only)."""
    import pandas as pd
    from sharpbl import p2f_pilot as P, run_p2
    cat = pd.read_csv(ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv", low_memory=False)
    s = run_p2.add_activity(run_p2.samples(cat)["S"], run_p2.load_silso())
    s = s[np.isfinite(s[P.ACT])].reset_index(drop=True)
    return align(design.HARPNUM.to_numpy(), s[["HARPNUM", "gamma"]])
