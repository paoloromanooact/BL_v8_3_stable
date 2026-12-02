"""Conservative metadata inventory of the remaining SFT pool for future BT assessment."""
import csv
from collections import Counter
from pathlib import Path
import sys


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def census(pool, sample):
    by_id = {int(row["HARPNUM"]): row for row in pool}
    selected = {int(row["HARPNUM"]) for row in sample}
    if len(by_id) != len(pool) or len(selected) != len(sample) or not selected <= by_id.keys():
        raise ValueError("Identificativi del bacino o del campione incoerenti.")
    parent = {h: h for h in by_id}

    def find(h):
        while parent[h] != h:
            parent[h] = parent[parent[h]]
            h = parent[h]
        return h

    items = [(h, row["family_id"].strip(), float(row["t0_days"]), float(row["t1_days"]))
             for h, row in by_id.items()]
    for idx, (h, family, start, end) in enumerate(items):
        for other, ofamily, ostart, oend in items[idx + 1:]:
            share_family = bool(family) and family == ofamily
            intersect = start <= oend and ostart <= end
            if share_family or intersect:
                parent[find(h)] = find(other)
    blocked = {find(h) for h in selected}
    rest = by_id.keys() - selected
    keep = {h for h in rest if find(h) not in blocked}
    total = Counter(row["cell"] for row in pool)
    open_count = Counter(by_id[h]["cell"] for h in rest)
    safe_count = Counter(by_id[h]["cell"] for h in keep)
    return total, open_count, safe_count, sum(not by_id[h]["family_id"].strip() for h in keep), len({find(h) for h in keep})


if __name__ == "__main__":
    root = Path(sys.argv[1])
    pool = read(root / "reviews/SFT_OBSERVED_TOBS_ALLCELLS_20261130/ELIGIBLE_POOL.csv")
    sample = read(root / "reviews/SFT_OBSERVED_SAMPLE_20261130/SAMPLE.csv")
    print("# BT — censimento prudenziale di un possibile bacino distinto\n")
    print("Corrispondenze per HARPNUM, famiglia P1e nota o sovrapposizione delle finestre T_OBS.")
    print("Le componenti si calcolano sull’intero bacino. Ogni sovrapposizione temporale basta a collegare due coppie,")
    print("anche a latitudini diverse. Questo filtro include tutti i collegamenti del grafo SFT e può scartare più coppie.")
    print("Non è stata fatta un’estrazione. Sono stati letti solo i CSV dei metadati.\n")
    total, open_count, safe, unknown, components = census(pool, sample)
    print("| Cella | Bacino eleggibile | Fuori dalle 72 | Fuori dalle componenti delle 72 |")
    print("|---|---:|---:|---:|")
    for cell in sorted(total):
        print(f"| {cell.replace('|', '/')} | {total[cell]} | {open_count[cell]} | {safe[cell]} |")
    print(f"| Totale | {sum(total.values())} | {sum(open_count.values())} | {sum(safe.values())} |")
    print(f"\nNel sottoinsieme prudenziale rimangono {components} componenti e {unknown} coppie con famiglia mancante.")
    print("I conteggi descrivono candidati da verificare. La cecità dipende anche da eventuali analisi precedenti.")
