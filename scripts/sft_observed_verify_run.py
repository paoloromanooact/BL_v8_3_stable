"""Entry point for the frozen SFT verification sample."""
import argparse
from datetime import datetime, time, timedelta
import json
from pathlib import Path
from zoneinfo import ZoneInfo

import sft_observed_dev_run as development
from sft_observed_verify_sample import digest, verification_rows


LOCAL = ZoneInfo("Europe/Rome")
DEVELOPMENT_PRODUCTS = ("MAIN.csv", "CONVERGENCE.csv", "TIMING.csv")


def night_deadline(now, requested):
    local = now.astimezone(LOCAL)
    if time(9) <= local.time() < time(18):
        raise ValueError("La verifica si esegue dalle 18:00 alle 09:00, ora italiana.")
    end_date = local.date() + timedelta(days=int(local.hour >= 18))
    end = datetime.combine(end_date, time(9), LOCAL)
    if requested is None:
        return end
    if requested.utcoffset() is None or not local.timestamp() < requested.timestamp() <= end.timestamp():
        raise ValueError("La scadenza deve essere futura e dentro la finestra notturna.")
    return requested


def code_hashes():
    scripts = Path(__file__).resolve().parent
    code = {path: development.ROOT / path for path in development.CODE}
    for name in (
        "sft_observed_verify_run.py",
        "sft_observed_verify_sample.py",
        "sft_observed_summary.py",
        "sft_observed_summary_recount.py",
    ):
        code[f"scripts/{name}"] = scripts / name
    return {name: digest(path) for name, path in code.items()}


def preflight(register, receipt, dev_meta, out):
    if not receipt.is_file():
        raise ValueError("Manca la ricevuta del registro delle scelte.")
    frozen = json.loads(receipt.read_text())
    approval = frozen.get("approval")
    if frozen.get("authorized") is not True or not isinstance(approval, str) or not approval.strip():
        raise ValueError("Manca il via dell'utente nella ricevuta.")
    stamp = frozen.get("frozen_at")
    if not isinstance(stamp, str) or datetime.fromisoformat(stamp).utcoffset() is None:
        raise ValueError("Manca l'ora di congelamento con fuso orario.")
    inputs = {
        "register_sha256": register,
        "sample_meta_sha256": development.SAMPLE_DIR / "META.json",
        "development_meta_sha256": dev_meta,
    }
    for key, path in inputs.items():
        if frozen[key] != digest(path):
            raise ValueError(f"Impronta diversa dalla ricevuta: {path.name}")
    dev = json.loads(dev_meta.read_text())
    if dev.get("set") != "development" or dev.get("status") != "complete" or dev.get("pairs_done") != 24:
        raise ValueError("Lo sviluppo deve avere tutte le 24 coppie completate.")
    if dev.get("pairs_missing") != [] or dev.get("sample_meta_sha256") != frozen["sample_meta_sha256"]:
        raise ValueError("Il riepilogo dello sviluppo non corrisponde al campione congelato.")
    if dev.get("receipt_sha256") != digest(development.P.FREEZE):
        raise ValueError("Lo sviluppo fa riferimento a un'altra ricevuta del campione.")
    for name in DEVELOPMENT_PRODUCTS:
        product = dev_meta.parent / name
        if not product.is_file() or digest(product) != dev.get("products_sha256", {}).get(name):
            raise ValueError(f"Prodotto dello sviluppo assente o alterato: {name}")
    if frozen["code_sha256"] != code_hashes():
        raise ValueError("Il codice di esecuzione differisce dalla ricevuta.")
    rows = verification_rows(development.SAMPLE_DIR, development.P.FREEZE)
    allowed = {int(row["HARPNUM"]) for row in rows}
    identity = {
        "set": "verification",
        "register_receipt_sha256": digest(receipt),
        "sample_meta_sha256": frozen["sample_meta_sha256"],
        "receipt_sha256": digest(development.P.FREEZE),
    }
    if out.exists():
        if out.resolve() == dev_meta.parent.resolve():
            raise ValueError("La directory dello sviluppo non può contenere la verifica.")
        if (out / "META.json").exists():
            stored = json.loads((out / "META.json").read_text())
            if any(stored.get(k) != v for k, v in identity.items()):
                raise ValueError("La directory contiene prodotti con provenienza diversa.")
        for path in (out / "PAIRS").glob("*.json"):
            stored = json.loads(path.read_text())
            if int(path.stem) not in allowed or stored.get("ident") != identity:
                raise ValueError(f"Coppia con provenienza diversa: {path.name}")
    return rows, identity


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--register", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--development-meta", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--run", action="store_true")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--mem-gb", type=float)
    parser.add_argument("--deadline", type=datetime.fromisoformat)
    args = parser.parse_args()
    if args.workers < 1 or (args.mem_gb is not None and args.mem_gb <= 0):
        parser.error("Usare un numero positivo di processi e un tetto di memoria positivo.")
    try:
        deadline = night_deadline(datetime.now(LOCAL), args.deadline) if args.run else None
        rows, identity = preflight(args.register, args.receipt, args.development_meta, args.out)
    except (OSError, KeyError, ValueError) as error:
        parser.exit(2, f"Verifica rifiutata: {error}\n")
    if args.check:
        print(f"Preflight OK: {len(rows)} coppie di verifica.")
        return
    frame = development.pd.DataFrame(rows)
    frame["HARPNUM"] = frame["HARPNUM"].astype(int)
    footprints = development.pd.read_csv(development.SAMPLE_DIR / "FOOTPRINTS.csv")
    units = development.work_units(frame, footprints)
    run = development.run_pairs(
        frame, development.FITS, args.out, development.P.TRANSPORTS, development.KINDS, (),
        workers=args.workers, deadline=deadline.timestamp(),
        units=units, extra_meta=identity, mem_mb=1024 * args.mem_gb if args.mem_gb else None,
    )
    print(json.dumps({key: run[key] for key in ("status", "pairs_done", "pairs_missing")}))


if __name__ == "__main__":
    main()
