"""SFT observed pilot: manifest proposed for the freeze receipt of §4 (draft revision 5), from local files only.

Checks before writing:
- every keys.json of the eligible pool (primary and control) is listed in KEYS_MANIFEST.csv with its current SHA-256;
- the cell counts of the eligible pool;
- at least 18 pairs per cell.
No pixel and no map is read; nothing is drawn (the draw and the split follow the freeze).

Writes MANIFEST.json (SHA of the protocol text, of the P1 catalogue, of the eligible pool and of the keys manifest, of
every product of the T_OBS check, of the code listed by scripts/sft_observed_sample.py, seeds and counts) and
RECEIPT_PROPOSAL.json: the fields of docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_FREEZE.json except freeze_commit (the commit
that will hold the frozen text) and the non-blindness text to be approved.

    .venv/bin/python scripts/sft_observed_freeze_manifest.py --pool-dir reviews/SFT_OBSERVED_TOBS_ALLCELLS_20261130 --out <dir>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import sft_observed_sample as SMP  # noqa: E402  (CODE list of the receipt)

PROTOCOL = ROOT / "docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_DRAFT.md"
CATALOG = ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pool-dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pd_dir, out = Path(a.pool_dir), Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    pool = pd.read_csv(pd_dir / "ELIGIBLE_POOL.csv")
    km = pd.read_csv(pd_dir / "KEYS_MANIFEST.csv")
    listed = dict(zip(km.path, km.sha256))
    used = sorted(set(pool.keys_p) | set(pool.keys_c))
    missing = [p for p in used if p not in listed]
    changed = [p for p in used if p in listed and sha(ROOT / p) != listed[p]]
    cells = pool.cell.value_counts().to_dict()
    problems = ([f"keys.json not in the manifest: {len(missing)}"] if missing else []) + ([f"keys.json changed: {len(changed)}"] if changed else []) \
        + [f"cell {c} below 18 ({n})" for c, n in cells.items() if n < 18]
    if problems:
        sys.exit("refused: " + "; ".join(problems))
    out.mkdir(parents=True)
    products = {f.name: sha(f) for f in sorted(pd_dir.iterdir()) if f.is_file()}
    code = {rel: sha(ROOT / rel) for rel in SMP.CODE}
    manifest = dict(protocol=str(PROTOCOL.relative_to(ROOT)), protocol_sha256=sha(PROTOCOL), catalog=str(CATALOG.relative_to(ROOT)),
                    catalog_sha256=sha(CATALOG), pool_dir=str(pd_dir), eligible_pool_sha256=products["ELIGIBLE_POOL.csv"],
                    keys_manifest_sha256=products["KEYS_MANIFEST.csv"], tobs_check_products_sha256=products, code_sha256=code,
                    seeds=dict(draw=36_200_000, split=36_200_001), per_cell=18, eligible_pairs=int(len(pool)), cells=cells,
                    keys_json_used=len(used), keys_json_identical_copies=int((km.role == "identical_copy").sum()),
                    note="proposed for the freeze; regenerate after any change of the protocol text or of the code")
    (out / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    receipt = dict(sha256=manifest["protocol_sha256"], catalog_sha256=manifest["catalog_sha256"], eligible_pool_sha256=manifest["eligible_pool_sha256"],
                   keys_manifest_sha256=manifest["keys_manifest_sha256"], code_sha256=code, freeze_commit="<commit holding the frozen text>",
                   not_blind="<to be approved: metadata counts (pool, cells, feasibility) known; no map of the sample opened>")
    (out / "RECEIPT_PROPOSAL.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(dict(eligible_pairs=len(pool), cells=cells, keys_json_used=len(used), protocol_sha256=manifest["protocol_sha256"][:16])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
