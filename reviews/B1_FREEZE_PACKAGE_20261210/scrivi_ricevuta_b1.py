"""B1 freeze receipt, written from the BL root AFTER the freeze commit of docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION.md. Reads no
observed outcome. It runs the B1 selftest first, then fingerprints the text, the modules loaded by the selftest (same analysis
as --run), the inputs (scripts/b1_polar_attribution.input_files), the bootstrap seed, the approval and the freeze commit, and
checks B1's own gate on the new receipt (git checks off; the run repeats them).

    .venv/bin/python reviews/B1_FREEZE_PACKAGE_20261210/scrivi_ricevuta_b1.py <FREEZE_COMMIT> "<approval>"
    .venv/bin/python reviews/B1_FREEZE_PACKAGE_20261210/scrivi_ricevuta_b1.py --dry-run     (temporary copies only)
"""
import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "python")]
import b1_polar_attribution as B  # noqa: E402

NOT_BLIND = ("B_obs al CR 2308 noto da B2 (testo §11); ΔB_W, classi e ΔB_emersione mai calcolati sui dati osservati; "
             "letti solo metadati e copertura in pixel delle sinottiche.")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def receipt(text, fc, approval):
    return dict(sha256=sha(text), freeze_commit=fc, code_sha256={m: sha(ROOT / m) for m in B.local_modules()},
                inputs_sha256={str(p): sha(p) for p in B.input_files()}, seed=B.SEED_BOOT, approval=approval,
                not_blind=NOT_BLIND)


def main(argv):
    if argv and argv[0] == "--dry-run":
        assert B.selftest(), "selftest failed"
        with tempfile.TemporaryDirectory() as td:
            txt = Path(td) / "t.md"
            txt.write_bytes((ROOT / "docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION_DRAFT.md").read_bytes())
            rec = Path(td) / "r.json"
            rec.write_text(json.dumps(receipt(txt, "a" * 40, "dry run")))
            iss = B.gate_issues(receipt=rec, text=txt, check_git=False)
        print("dry run: gate issues with git checks off:", iss)
        return not iss
    fc, approval = argv[0], argv[1]
    if not (len(fc) == 40 and all(c in "0123456789abcdef" for c in fc)) or not approval.strip():
        sys.exit("refused: full freeze commit SHA and approval required")
    if not B.TEXT.exists() or B.FREEZE.exists():
        sys.exit("refused: frozen text missing or receipt already present")
    if not B.selftest():
        sys.exit("refused: B1 selftest failed")
    B.FREEZE.write_text(json.dumps(receipt(B.TEXT, fc, approval), indent=1, ensure_ascii=False) + "\n")
    iss = B.gate_issues(check_git=False)
    print("receipt written:", B.FREEZE.relative_to(ROOT), "| gate issues with git checks off:", iss)
    return not iss


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]) else 1)
