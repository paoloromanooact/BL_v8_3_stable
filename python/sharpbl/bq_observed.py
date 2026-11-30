"""BQ-HMI observed response: freeze gate and loader (draft rev. 5.1). Nothing here is used before the freeze.

- freeze_problems(): the BQ-HMI freeze receipt (docs/PROTOCOL_BQ_HMI_FREEZE.json) must hold sha256 (protocol text),
  manifest_sha256 (META.json of the observed-input manifest), inputs_sha256 {path: sha} (P1 catalogue, SILSO),
  code_sha256 {path: sha}, freeze_commit (an ancestor of HEAD holding the protocol with the same SHA) and not_blind (non
  empty text); every listed file must still have its SHA; the tracked tree must be clean.
- authorize_job(): before the response is read, the products of the observed-input manifest must have the SHA declared
  in its META, the design keys must have the SHA of the manifest, and the requested job must equal ONE authorized row of
  JOBS_OBSERVED.csv (kind, variant, block, model, v, buffer, mask, seeds and strides).
- observed_gamma(design): the P2 response gamma = sign(lat) * degrees(arcsin(clip(sintilt, -1, 1))) of the sample S
  with the activity, aligned record by record with the design on the key (HARPNUM, T_REC) (identical ordered keys,
  otherwise refused). Called only after freeze_problems() and authorize_job() returned no problem.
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


def align(design_keys, sample):
    """gamma of `sample` (columns HARPNUM, T_REC, gamma) in the order of the design; refused unless the ordered keys
    (HARPNUM, T_REC) are identical (same records, same order, no duplicate, no missing value)."""
    dk = [(int(h), str(t)) for h, t in design_keys]
    sk = [(int(h), str(t)) for h, t in zip(sample["HARPNUM"], sample["T_REC"])]
    if sk != dk or len(set(dk)) != len(dk):
        raise ValueError("observed sample and design differ in records, keys or order")
    g = np.asarray(sample["gamma"], float)
    if not np.isfinite(g).all():
        raise ValueError("non-finite observed response")
    return g


def authorize_job(manifest_dir, job, design_keys_sha256):
    """Problems (list) that forbid reading the response for `job` (dict with kind, variant, block_id, model, v,
    buffer_cr, mask_sha256, seed_smc, smc_stride, seed_chain, chain_stride; '' where not applicable)."""
    import csv
    md = Path(manifest_dir)
    meta = json.loads((md / "META.json").read_text())
    probs = [f"manifest product changed: {f}" for f, h in meta["products_sha256"].items() if not (md / f).exists() or _sha(md / f) != h]
    if meta.get("keys_sha256") != design_keys_sha256:
        probs.append("design keys (HARPNUM, T_REC) differ from the manifest")
    rows = list(csv.DictReader((md / "JOBS_OBSERVED.csv").open()))
    want = {k: str(v) for k, v in job.items()}
    match = [r for r in rows if all(r.get(k, "") == v for k, v in want.items())]
    if len(match) != 1:
        probs.append(f"job not authorized by the manifest (rows matching: {len(match)}): {want}")
    return probs


def observed_gamma(design):
    """Observed P2 response for the design records (after the freeze and the job authorization only)."""
    import pandas as pd
    from sharpbl import p2f_pilot as P, run_p2
    cat = pd.read_csv(ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv", low_memory=False)
    s = run_p2.add_activity(run_p2.samples(cat)["S"], run_p2.load_silso())
    s = s[np.isfinite(s[P.ACT])].reset_index(drop=True)
    return align(list(zip(design.HARPNUM, design.T_REC)), s[["HARPNUM", "T_REC", "gamma"]])
