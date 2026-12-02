"""Format the recounted mappa–bipolo results without rerunning the pilot."""
import argparse
import csv
from hashlib import sha256
import json
import math
from pathlib import Path


REFERENCE = "eta466.8_du0.025"
TIMES = ("0", "27d", "0.5y", "1y", "3y")
REPRESENTATIONS = ("B_point", "B_gauss_area", "B_gauss_2deg", "B_gauss_4deg")


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def number(value, suffix="", scale=1):
    if not value or not math.isfinite(float(value)):
        return "—"
    return f"{scale * float(value):.3g}{suffix}"


def readout(run, receipt_path):
    meta = json.loads((run / "META.json").read_text())
    if meta.get("run_valid") is not True:
        raise ValueError(f"Corsa senza esito valido: {meta.get('numerical_status')}, {meta.get('technical_status')}.")
    receipt = json.loads(receipt_path.read_text())
    if receipt.get("partial") is not False or receipt.get("total", 0) <= 0 or receipt.get("passed") != receipt["total"]:
        raise ValueError("Il riconteggio indipendente è parziale o contiene controlli falliti.")
    for name in ("META.json", "SUMMARY.csv", "DENOMINATORS.csv"):
        value = digest(run / name)
        if value != receipt["outputs_sha256"][name] or (name != "META.json" and value != meta["products_sha256"][name]):
            raise ValueError(f"Impronta discordante per {name}.")
    strata = [r for r in read_csv(run / "DENOMINATORS.csv") if float(r["threshold"]) == 100]
    selected = sum(int(r["selected"]) for r in strata)
    succeeded = sum(int(r["region_ok"]) for r in strata)
    if selected != meta["sample"] or succeeded != meta["regions_ok_100G"]:
        raise ValueError("Denominatori e META discordanti.")
    all_rows = read_csv(run / "SUMMARY.csv")
    use = [r for r in all_rows if r["group"] == "all" and float(r["threshold"]) == 100 and r["transport"] == REFERENCE]
    rows = {(r["representation"], r["time"]): r for r in use}
    if not rows or len(rows) != len(use):
        raise ValueError("Righe aggregate del trasporto di riferimento assenti o duplicate.")
    print("# SFT mappa–bipolo — risultato del confronto sul dipolo\n")
    print(f"**{succeeded}/{selected} regioni utilizzabili** alla soglia di 100 G. Riconteggio {receipt['passed']}/{receipt['total']}.")
    print(f"Trasporto di riferimento. Griglia N = {meta['n_cells']}. Il dipolo è quello assiale simulato.")
    print("\nΔD = D_bipolo − D_mappa. Le mediane e i quantili sono pesati con N/n.")
    print("Il rapporto r = ΔD/|D_mappa| usa solo i casi risolti. I quantili 10–90 descrivono la dispersione fra regioni.")
    print("L’accordo di segno a 3 anni usa i soli segni risolti.\n")
    print("| Tempo | Bipolo | Coppie | Mediana di abs(ΔD) (G) | r mediano [q10; q90] | r risolti / sotto soglia / non risolti | Segni concordi a 3 anni |")
    print("|---|---|---:|---:|---|---|---|")
    for time in TIMES:
        for rep in REPRESENTATIONS:
            row = rows.get((rep, time))
            if row is None:
                print(f"| {time} | {rep} | 0 | — | — | — | — |")
                continue
            resolved, small, unresolved = (int(row[k]) for k in ("n_ratio_resolved", "n_below_ratio_threshold", "n_ratio_unresolved"))
            n = int(row["n"])
            if resolved + small + unresolved != n or n > succeeded:
                raise ValueError(f"Denominatori incoerenti per {rep}, {time}.")
            ratio = number(row["ratio_median_w"], "%", 100)
            if resolved:
                ratio += f" [{number(row['ratio_q10_w'], '%', 100)}; {number(row['ratio_q90_w'], '%', 100)}]"
            sign = "—"
            if time == "3y":
                unresolved_sign = int(row["n_sign_unresolved"])
                if not 0 <= unresolved_sign <= n:
                    raise ValueError(f"Denominatore dei segni incoerente per {rep}.")
                sign = f"{number(row['same_sign_w'], '%', 100)} su {n - unresolved_sign}/{n} risolti"
            print(f"| {time} | {rep} | {n} | {number(row['abs_dD_median_w'])} | {ratio} | {resolved} / {small} / {unresolved} | {sign} |")
    print("\nIl confronto misura l’effetto della rappresentazione della regione nello stesso trasporto.")
    print("Le misure contro le mappe successive e il bilancio polare appartengono agli altri passaggi del piano.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("recount_receipt", type=Path)
    args = parser.parse_args()
    try:
        readout(args.run, args.recount_receipt)
    except (OSError, KeyError, ValueError) as error:
        parser.exit(2, f"Riepilogo sospeso: {error}\n")
