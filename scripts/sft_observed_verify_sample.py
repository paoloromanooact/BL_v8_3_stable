"""Metadata check for the frozen SFT verification sample."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verification_rows(sample_dir, sample_receipt, requested=None):
    meta = json.loads((sample_dir / "META.json").read_text())
    if meta["receipt_sha256"] != digest(sample_receipt):
        raise ValueError("Il campione fa riferimento a un'altra ricevuta.")
    products = meta["products_sha256"]
    if not {"SAMPLE.csv", "FOOTPRINTS.csv"} <= products.keys():
        raise ValueError("Nel campione mancano le impronte di SAMPLE.csv o FOOTPRINTS.csv.")
    for name, expected in products.items():
        if Path(name).name != name or digest(sample_dir / name) != expected:
            raise ValueError(f"Prodotto del campione alterato: {name}")
    with (sample_dir / "SAMPLE.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    ids = [int(row["HARPNUM"]) for row in rows]
    if len(ids) != 72 or len(set(ids)) != 72:
        raise ValueError("Il campione deve contenere 72 HARP distinte.")
    if {row["set"] for row in rows} != {"development", "verification"}:
        raise ValueError("Il campione contiene uno split inatteso.")
    verify = [row for row in rows if row["set"] == "verification"]
    cells = Counter(row["cell"] for row in verify)
    development = Counter(row["cell"] for row in rows if row["set"] == "development")
    if len(cells) != 4 or any(n != 12 for n in cells.values()):
        raise ValueError("La verifica deve contenere 12 HARP in ciascuna delle quattro celle.")
    if development != Counter({cell: 6 for cell in cells}):
        raise ValueError("Lo sviluppo deve contenere 6 HARP nelle stesse quattro celle.")
    if requested is None:
        return verify
    allowed = {int(row["HARPNUM"]) for row in verify}
    if set(requested) - allowed:
        raise ValueError("Richiesta una HARP esterna alla verifica.")
    return [row for row in verify if int(row["HARPNUM"]) in requested]
