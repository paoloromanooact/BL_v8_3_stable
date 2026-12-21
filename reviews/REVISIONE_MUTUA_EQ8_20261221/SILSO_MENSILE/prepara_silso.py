"""Audit dei predittori mensili SILSO per le eq. (15)–(16) e dell'integrale di SSN per l'eq. (23)."""
import argparse
import calendar
import csv
from collections import defaultdict
from datetime import date
import hashlib
import json
from math import fsum, sqrt
from pathlib import Path

import numpy as np
from scipy.signal import savgol_coeffs

WINDOW = 7
CENTRE = WINDOW // 2
DAYS_PER_MONTH = 365.2425 / 12
SMOOTH = savgol_coeffs(WINDOW, 2, use="dot")
DERIVATIVE = savgol_coeffs(WINDOW, 2, deriv=1, delta=DAYS_PER_MONTH, use="dot")
CHANNELS = ("totale", "N", "S")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def month_number(m):
    return 12 * m[0] + m[1] - 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mwo", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    folder = args.mwo / "data/external/SILSO_HEMI"
    monthly = folder / "SN_m_hem_V2.0.csv"
    daily = folder / "SN_d_hem_V2.0.csv"
    minima = args.mwo / "results/sindy/external_checks/S34_minima/MINIMI_SILSO.csv"
    checksums = dict((name, digest) for digest, name in
                     (line.split() for line in (folder / "SHA256.txt").read_text().splitlines()))
    for path in (daily, monthly):
        if sha(path) != checksums[path.name]:
            raise ValueError(f"SILSO file with unexpected SHA-256: {path.name}")
    daily_values = defaultdict(dict)
    with daily.open() as f:
        for r in csv.reader(f, delimiter=";"):
            day = date(*(int(v) for v in r[:3]))
            key = (day.year, day.month)
            if day.day in daily_values[key]:
                raise ValueError(f"Duplicate SILSO day: {day}")
            daily_values[key][day.day] = tuple(float(v) for v in r[4:7])
    with minima.open() as f:
        cycle_starts = sorted((month_number((int(r["year"]), int(r["month"]))), int(r["cycle"]))
                              for r in csv.DictReader(f))
    out = []
    last = None
    with monthly.open() as f:
        for r in csv.reader(f, delimiter=";"):
            y, m = map(int, r[:2])
            this = month_number((y, m))
            if last is not None and this != last + 1:
                raise ValueError(f"Nonconsecutive month: {y}-{m}")
            last = this
            cycle = max(c for start, c in cycle_starts if start <= this)
            ncalendar = calendar.monthrange(y, m)[1]
            for i, label in enumerate(CHANNELS):
                recorded = [d[i] for d in daily_values[(y, m)].values() if d[i] >= 0]
                official = float(r[3 + i])
                integral = fsum(recorded) if len(recorded) == ncalendar else None
                daily_mean = integral / ncalendar if integral is not None else None
                sign = 1 if cycle % 2 == 0 else -1
                out.append(dict(mese=f"{y:04d}-{m:02d}", emisfero=label, ciclo=cycle,
                                ssn_mensile=official if official >= 0 else None, giorni_validi=len(recorded),
                                giorni_calendario=ncalendar, ssn_media_giornaliera=daily_mean,
                                ssn_integrale_giorni=integral, definitivo=int(r[-1]),
                                T_con_segno=sign * sqrt(official) if official >= 0 else None,
                                T_SG7=None, Tdot_SG7_al_giorno=None, finestra_attraversa_minimo=None))
    if not out:
        raise ValueError("SILSO monthly file is empty")
    for label in CHANNELS:
        rows = [r for r in out if r["emisfero"] == label]
        for j in range(CENTRE, len(rows) - CENTRE):
            piece = rows[j-CENTRE:j+CENTRE+1]
            vals = [r["T_con_segno"] for r in piece]
            row = rows[j]
            row["finestra_attraversa_minimo"] = piece[0]["ciclo"] != piece[-1]["ciclo"]
            if all(v is not None for v in vals):
                row["T_SG7"] = float(SMOOTH @ vals)
                row["Tdot_SG7_al_giorno"] = float(DERIVATIVE @ vals)
    assert np.isclose(SMOOTH @ np.ones(WINDOW), 1)
    assert np.isclose(DERIVATIVE @ (5 + 2 * DAYS_PER_MONTH * np.arange(WINDOW)), 2)
    assert all(r["T_con_segno"] is None or np.isclose(r["T_con_segno"]**2, r["ssn_mensile"]) for r in out)
    assert all(r["ssn_integrale_giorni"] is None or r["giorni_validi"] == r["giorni_calendario"] for r in out)
    info = {}
    for label in CHANNELS:
        rows = [r for r in out if r["emisfero"] == label]
        comparisons = [abs(r["ssn_mensile"] - r["ssn_media_giornaliera"]) for r in rows
                       if r["ssn_mensile"] is not None and r["ssn_media_giornaliera"] is not None]
        info[label] = dict(mesi=len(rows), provvisori=sum(r["definitivo"] == 0 for r in rows),
                           integrali_completi=sum(r["ssn_integrale_giorni"] is not None for r in rows),
                           finestre_sg_valide=sum(r["Tdot_SG7_al_giorno"] is not None for r in rows),
                           finestre_sg_al_minimo=sum(r["finestra_attraversa_minimo"] is True for r in rows),
                           massimo_scarto_media_giornaliera=max(comparisons))
    args.out.mkdir(parents=True, exist_ok=True)
    result = args.out / "SILSO_MENSILE_T_TDOT.csv"
    with result.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=out[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)
    meta = dict(stato="predittori preliminari prima della revisione reciproca",
                primo_mese=out[0]["mese"], ultimo_mese=out[-1]["mese"], stimatore="SG quadratico su 7 mesi civili",
                giorni_per_mese=DAYS_PER_MONTH, scala_tau="indeterminata",
                fonti={str(p.relative_to(args.mwo)): sha(p) for p in (monthly, daily, minima)},
                dati=info, csv_sha256=sha(result))
    (args.out / "AUDIT_SILSO_MENSILE.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
