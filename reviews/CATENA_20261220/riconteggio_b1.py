#!/usr/bin/env python3
"""Riconteggio della campagna B1 a partire dalle statistiche salvate."""

import csv
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "results/EQ8_B1_MWO"
DEST = Path(__file__).resolve().parent
MARGINS = (0.05, 0.1, 0.2, 0.3)
YEARS = (0.25, 0.5, 1, 2, 3, 5)
TAU = (0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 800, 1000, 1200,
       1600, 2000, 2400, 3000, 3650, 4400, 5500)
SCORES = ("O1", "detect_general", "form2", "s0", "pred1", "eq19", "m1_over_m0")
RESIDUALS = ("log_sd_cell", "ar1_cell", "kurtosis_within", "ar2_cell")
NULLS = ({"kind": "M0"}, {"kind": "M1"}, {"kind": "M3", "lag": 3},
         {"kind": "M5", "kappa": 3}, {"kind": "M5", "kappa": 8})
M2 = tuple({"kind": "M2", "delta": m} for m in MARGINS)
VARIANTS = ((23, {"boot": "blocks"}), (28, {"t_error": True}))
TAU_SCENARIOS = {
    **{5 + i: (f"delta {m}", truth) for i, (m, truth) in enumerate(zip(MARGINS, M2))},
    **{9 + i: (f"tau {y} yr", {"kind": "M2tau", "tau_yr": y})
       for i, y in enumerate(YEARS)},
    **{15 + i: (f"tau {y} yr, amp {a:.0%}", {"kind": "M2tau", "tau_yr": y, "amp": a})
       for i, (a, y) in enumerate((a, y) for a in (0.05, 0.2) for y in (1, 3, 5))},
}


def scenario_map():
    cases = {i: (4, truth, {}) for i, truth in enumerate(NULLS + M2)}
    for slot in range(9, 21):
        cases[slot] = (4, TAU_SCENARIOS[slot][1], {})
    cases[21] = (4, {"kind": "M4_rise", "delta": 0.2}, {})
    cases[22] = (4, {"kind": "M2_rate_only", "delta": 0.2}, {})
    for slot, variant in VARIANTS:
        for offset, truth in enumerate((NULLS[1],) + M2):
            cases[slot + offset] = (4, truth, variant)
    for i, node in enumerate((0, 2, 6, 8)):
        cases[50 + 2 * i] = (node, NULLS[1], {})
        cases[51 + 2 * i] = (node, M2[2], {})
    for node in range(9):
        for offset, truth in enumerate(NULLS + M2):
            cases[100 + 10 * node + offset] = (node, truth, {})
    return cases


def load_replicates():
    buckets = {level: defaultdict(list) for level in ("C2", "R1")}
    cases = scenario_map()
    seen = defaultdict(set)
    digest = hashlib.sha256()
    with (SOURCE / "REPLICATES_B1.jsonl").open("rb") as stream:
        for line in stream:
            digest.update(line)
            row = json.loads(line)
            slot, seed = row["slot"], row["seed"]
            calibration = slot >= 100
            phase = "cal" if calibration else "ver"
            index = slot - 40 if calibration else slot
            replica = seed - (37_900_000 + 400 * index + (0 if calibration else 200))
            r1 = (140 <= slot <= 148 and replica < 99) if calibration else (slot < 9 and replica < 100)
            if (not 0 <= replica < (199 if calibration else 200)
                    or replica in seen[slot] or phase != row["phase"]
                    or (row["node"], row["truth"], row["variant"]) != cases[slot]
                    or ("R1" in row) != r1):
                raise ValueError(f"Metadati incompatibili per slot {slot}, seme {seed}")
            seen[slot].add(replica)
            for level in ("C2", "R1") if r1 else ("C2",):
                stat = row[level]
                if len(stat["tau_profile"]) != len(TAU):
                    raise ValueError(f"Profilo di τ incompleto per {level}, seme {seed}")
                if (("tau_true_profile" in stat)
                        != (row["truth"]["kind"] in {"M2", "M2tau"})):
                    raise ValueError(f"Profilo al τ vero incompatibile per {level}, seme {seed}")
                buckets[level][slot].append((seed, stat))
    for slot in cases:
        if len(seen[slot]) != (199 if slot >= 100 else 200):
            raise ValueError(f"Slot {slot} incompleto")
    return buckets, digest.hexdigest()


def order_stat(values, q, upper=True):
    ordered = sorted(values)
    rank = q * (len(ordered) - 1)
    return ordered[math.ceil(rank) if upper else math.floor(rank)]


def residuals(stat):
    m1 = stat["adequacy"]["M1"]
    return (math.log(m1["sd_cell"]), m1["ar1_cell"],
            stat["extra"]["kurtosis_within"], stat["extra"]["ar2_cell"])


def calibrate(buckets):
    cutoffs, coordinates, tails = {}, {}, {}
    for slot in sorted(buckets):
        if slot < 100 or slot % 10:
            continue
        node = str((slot - 100) // 10)
        null_samples = [[stat for _, stat in buckets[i]] for i in range(slot, slot + 5)]
        dynamic = {str(m): [stat for _, stat in buckets[slot + 5 + i]]
                   for i, m in enumerate(MARGINS)}
        cuts = {name: max(1e-8, *(order_stat((r[name] for r in sample), 0.95)
                                  for sample in null_samples)) for name in SCORES}
        cuts["margin"] = {m: order_stat((r["margins"][m] for r in sample), 0.99)
                          for m, sample in dynamic.items()}
        cuts["tau"] = order_stat((r["tau_true_profile"] for sample in dynamic.values()
                                  for r in sample), 0.95)
        cutoffs[node] = cuts
        axes = list(zip(*(residuals(stat)[:2] for stat in null_samples[1])))
        coordinates[node] = [statistics.median(axis) for axis in axes]
        tails[node] = [(order_stat(axis, 0.025, False), order_stat(axis, 0.975))
                       for axis in axes]
        if node == "4":
            scale = [statistics.stdev(axis) for axis in axes]
    return cutoffs, coordinates, scale, tails


def envelopes(coordinates, tails):
    limits = {}
    for bound, extreme, i in (("lo", min, 0), ("hi", max, 1)):
        limits[bound] = [tails[extreme(coordinates, key=lambda node: coordinates[node][axis])][axis][i]
                         for axis in range(2)]
    union = {"lo": [min(t[axis][0] for t in tails.values()) for axis in range(2)],
             "hi": [max(t[axis][1] for t in tails.values()) for axis in range(2)]}
    return limits, union


def classify(stat, cuts, centres, scale, limits, union):
    point = residuals(stat)[:2]
    distances = {node: sum(((z - c) / s) ** 2 for z, c, s in zip(point, centre, scale))
                 for node, centre in centres.items()}
    node = min(distances, key=distances.get)
    t = cuts[node]
    accepted_tau = [tau for tau, v in zip(TAU, stat["tau_profile"]) if v <= t["tau"]]
    identified = bool(stat["tau_defined"] and accepted_tau
                      and 0 < accepted_tau[0] and accepted_tau[-1] < TAU[-1])
    detected = stat["O1"] > t["O1"]
    precise = identified and accepted_tau[-1] <= 3 * accepted_tau[0]
    base = {name: stat[name] > t[name] for name in ("O1", "detect_general", "m1_over_m0")}
    base.update(identified=identified,
                form2=detected and identified and all(stat[s] > t[s] for s in ("form2", "s0")))
    true_profile = stat.get("tau_true_profile")
    covered = None if true_profile is None else true_profile <= t["tau"]
    decisions = []
    for bounds in (limits, union):
        inside = all(lo <= value <= hi for value, lo, hi in zip(point, bounds["lo"], bounds["hi"]))
        decision = dict(base, inside=inside, published=bool(detected and precise and inside))
        for m in MARGINS:
            key = str(m)
            decision[f"excl_{key}"] = inside and stat["delta"] < m and stat["margins"][key] > t["margin"][key]
        decisions.append(decision)
    return node, point, covered, *decisions


def rate(k, n):
    p = k / n
    z = 1.959964
    denominator = n + z * z
    centre = (k + z * z / 2) / denominator
    radius = z * math.sqrt(k * (1 - p) + z * z / 4) / denominator
    return [p, centre - radius, centre + radius]


def aggregate(decisions):
    count = Counter()
    for covered, flags in decisions:
        count.update(name for name, flag in flags.items() if flag)
        if covered is not None and flags["published"]:
            count.update({"tau_evaluable": 1, "tau_covered": int(covered)})
    n = len(decisions)
    row = {name: rate(count[name], n) for name in decisions[0][1] if name != "inside"}
    row.update(n=n, inside=count["inside"] / n)
    if count["tau_evaluable"]:
        total = count["tau_evaluable"]
        row["coverage_among_published"] = [*rate(count["tau_covered"], total), total]
    return row


def objectives(table, buckets):
    null_upper = [table[str(slot)]["O1"][2] for slot in range(5)]
    corners = {str(slot): table[str(slot)]["O1"] for slot in range(50, 58)}
    corner_upper = [corners[str(slot)][2] for slot in range(50, 58, 2)]
    powers = {str(m): table[str(5 + i)]["O1"] for i, m in enumerate(MARGINS)}
    o1 = dict(false_positive_upper=null_upper, power_delta=powers, corners=corners,
              corner_false_positive_upper=corner_upper)
    o1["pass"] = max(null_upper + corner_upper) <= 0.1 and powers["0.2"][1] >= 0.8
    o2, stability = {}, {}
    rng = np.random.default_rng(37_999_000)
    for i, m in enumerate(MARGINS):
        key = str(m)
        # L'ordine di deposito fissa l'associazione fra indici casuali e valori.
        values = np.asarray([stat["margins"][key] for _, stat in buckets[145 + i]])
        samples = values[rng.integers(len(values), size=(500, len(values)))]
        rank = math.ceil(0.99 * (len(values) - 1))
        boot = np.sort(samples, axis=1)[:, rank]
        stability[key] = dict(threshold=order_stat(values, 0.99),
                              bootstrap_q05_q95=np.quantile(boot, (0.05, 0.95)).tolist())
        checks = {}
        pairs = [(1, 5, {})] + [(slot, slot + 1, variant) for slot, variant in VARIANTS]
        for slot, dynamic_start, variant in pairs:
            observed = table[str(slot)][f"excl_{key}"][0]
            upper = table[str(dynamic_start + i)][f"excl_{key}"][2]
            checks[json.dumps(variant) if variant else "central"] = dict(
                false_exclusion_upper=upper, exclusion_at_zero=observed,
                ok=upper <= 0.05 and observed >= 0.8)
        o2[key] = dict(checks=checks, declarable=all(check["ok"] for check in checks.values()))
    any_margin = any(m["declarable"] for m in o2.values())
    o3 = {}
    for slot, (label, _) in TAU_SCENARIOS.items():
        row = table[str(slot)]
        published = row["published"]
        coverage = row.get("coverage_among_published")
        o3[label] = dict(published=published, coverage_among_published=coverage,
                         pass_=published[1] >= 0.8 and coverage is not None and coverage[0] >= 0.9)
    sp = table["21"]["form2"]
    return dict(O1=o1, O2=dict(margins=o2, pass_=any_margin), O2_threshold_stability=stability,
                O3=o3, form2_specificity=dict(under_M4_rise=sp, claimable=sp[2] <= 0.1),
                fit_access=o1["pass"] or any_margin)


def recount(level, buckets, writer):
    cuts, centres, scale, tails = calibrate(buckets)
    limits, union = envelopes(centres, tails)
    cases = scenario_map()
    tables = ({}, {})
    switches, node_counts = Counter(), {}
    for slot in sorted(s for s in buckets if s < 100):
        groups = ([], [])
        counts = Counter()
        for seed, stat in sorted(buckets[slot]):
            node, point, covered, literal, wide = classify(stat, cuts, centres, scale, limits, union)
            counts[node] += 1
            switches.update(flag for flag in literal if literal[flag] != wide[flag])
            writer.writerow(dict(livello=level, slot=slot, seme=seed, nodo_generatore=cases[slot][0],
                                 nodo_scelto=node, log_sd_cell=point[0], ar1_cell=point[1],
                                 dentro_involucro=literal["inside"], dentro_involucro_depositato=wide["inside"],
                                 O1=literal["O1"], tau_identificato=literal["identified"],
                                 tau_pubblicabile=literal["published"], tau_coperto=covered,
                                 forma2=literal["form2"],
                                 **{f"excl_{m}": literal[f"excl_{m}"] for m in MARGINS}))
            for group, flags in zip(groups, (literal, wide)):
                group.append((covered, flags))
        for table, group in zip(tables, groups):
            table[str(slot)] = aggregate(group)
        node_counts[str(slot)] = dict(sorted(counts.items()))
    intervals = {}
    for name, axis in zip(RESIDUALS, zip(*(residuals(stat) for _, stat in buckets[1]))):
        values = [v for v in axis if v is not None and math.isfinite(v)]
        intervals[name] = [order_stat(values, 0.025, False), order_stat(values, 0.975), len(values)]
    output = []
    for envelope, table in zip((limits, union), tables):
        summary = dict(level=level, thresholds=cuts, node_centres=centres, scale=scale,
                       envelope=envelope, table=table, adequacy_intervals=intervals)
        if level == "C2":
            summary.update(objectives(table, buckets))
        output.append(summary)
    audit = dict(nodi_per_slot=node_counts, decisioni_che_cambiano=dict(switches),
                 quantili_per_nodo=tails)
    return output[0], output[1], audit


def compare(recalculated, deposited):
    differences = {}
    maximum = 0.0
    leaves = 0

    def visit(a, b, path):
        nonlocal maximum, leaves
        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(a.keys() | b.keys()):
                field = f"{path}/{key}"
                if key in a and key in b:
                    visit(a[key], b[key], field)
                else:
                    differences[field] = dict(ricalcolato=a.get(key), depositato=b.get(key),
                                              presente_in_ricalcolo=key in a,
                                              presente_in_deposito=key in b, scarto=None)
        elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
            for index, (x, y) in enumerate(zip(a, b)):
                visit(x, y, f"{path}/{index}")
        else:
            leaves += 1
            if (isinstance(a, (float, int, np.floating, np.integer)) and not isinstance(a, bool)
                    and isinstance(b, (float, int)) and not isinstance(b, bool)):
                delta = float(a - b)
                maximum = max(maximum, abs(delta))
                if abs(delta) > 1e-12:
                    differences[path] = dict(ricalcolato=a, depositato=b, scarto=delta)
            elif type(a) is not type(b) or a != b:
                differences[path] = dict(ricalcolato=a, depositato=b, scarto=None)

    visit(recalculated, deposited, "")
    return dict(valori_confrontati=leaves, scarto_assoluto_massimo=maximum,
                differenze_oltre_tolleranza=differences)


def main():
    buckets, sha = load_replicates()
    comparison = {}
    columns = ["livello", "slot", "seme", "nodo_generatore", "nodo_scelto", "log_sd_cell", "ar1_cell",
               "dentro_involucro", "dentro_involucro_depositato", "O1", "tau_identificato",
               "tau_pubblicabile", "tau_coperto", "forma2", *(f"excl_{m}" for m in MARGINS)]
    with (DEST / "VERIFICA_CODEX_B1_REPLICHE.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, columns)
        writer.writeheader()
        for level, sample in buckets.items():
            literal, union, audit = recount(level, sample, writer)
            deposited = json.loads((SOURCE / f"SUMMARY_B1_{level}.json").read_text())
            comparison[level] = dict(ricalcolato=literal, scarto=compare(literal, deposited),
                                     involucro_come_depositato=union["envelope"],
                                     scarto_con_involucro_come_depositato=compare(union, deposited),
                                     repliche_calibrazione=sum(len(v) for s, v in sample.items() if s >= 100),
                                     repliche_verifica=sum(len(v) for s, v in sample.items() if s < 100),
                                     **audit)
    different = any(result["scarto"]["differenze_oltre_tolleranza"] for result in comparison.values())
    output = dict(tappa="B1 riepilogo", verdetto="MODIFICO" if different else "ACCETTO",
                  confronto=comparison, sha256_repliche=sha,
                  nodi_rumore={str(3 * i + j): [amplitude, bandwidth]
                               for i, amplitude in enumerate((0.75, 1, 1.33))
                               for j, bandwidth in enumerate((3, 6, 12))},
                  griglia_tau_giorni=TAU,
                  involucro_protocollo="Quantili dei nodi con centro minimo e massimo per coordinata (rev. 3).",
                  involucro_depositato="Minimo dei quantili inferiori e massimo dei quantili superiori fra tutti i nodi.",
                  tolleranza_assoluta=1e-12)
    path = DEST / "RICONTEGGIO_CODEX_B1_RIEPILOGO.json"
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(output, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    temporary.replace(path)


if __name__ == "__main__":
    main()
