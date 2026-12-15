#!/usr/bin/env python3
"""Paired R1/C2 empirical recalibration for the HMI equation (8), amendment C1.

Copy of the frozen protocol-C code with the amendment-C1 changes only: the within-cell
component is recentred in every cell (no second count of the within-cell noise), the
primary dependent-wild bandwidth is 12 CR, the variants are moving blocks of 12 CR,
L = 6, L = 24 and the low proxy error, new seeds and receipt, a truncated last
replicate line is dropped on resume, and the summary carries the post hoc prefix.

Run from the BL repository root. The self-test uses synthetic responses.
Production uses the published stage-B fit and requires its own receipt.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import fcntl
import json
import multiprocessing
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

# Honour the one-thread policy in both the driver and its worker processes.
for thread_variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[thread_variable] = "1"

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path("scripts").resolve()))
import eq8_hmi_r1 as E
import eq8_hmi_r1_observed as O
import eq8_hmi_protocolC as C


PROTOCOL = Path("docs/PROTOCOL_EQ8_HMI_C1_AMENDMENT.md")
PROTOCOL_C = Path("docs/PROTOCOL_EQ8_HMI_C_RECALIBRATION.md")
CODE_C = Path("scripts/eq8_hmi_protocolC.py")
RECEIPT_C = E.OUT / "FREEZE_PROTOCOL_C.json"
SUMMARY_C = E.OUT / "PROTOCOL_C" / "SUMMARY_C.json"
RECEIPT = E.OUT / "FREEZE_PROTOCOL_C1.json"
C_PAIRED = 7991
OBSERVED = E.OUT / "OBSERVED"
ROWS_R1 = OBSERVED / "ROWS_R1_sqrt_masked.csv"
ROWS_C2 = OBSERVED / "ROWS_C2_sqrt_masked.csv"
FIT = OBSERVED / "OBSERVED.json"
LEVELS = ("R1", "C2")
SEED = 37_450_000
BANDWIDTH = 12
BLOCK_SIZE = 12
VARIANTS = [
    {"cell_bootstrap": "moving_blocks"},
    {"bandwidth": 6},
    {"bandwidth": 24},
    {"proxy_error": "low"},
]
PREFIX = "dopo ricalibrazione post hoc (emendamento C1)"
STATS = ("sd_cell", "ar1_cell")
STATE = None


def tasks(_level=None):
    truths = E.NULLS + E.DYNAMIC + E.OTHER
    for j, variant in enumerate([{}, *VARIANTS]):
        choices = truths if j == 0 else [E.NULLS[1], *E.DYNAMIC]
        for i, truth in enumerate(choices):
            slot = i if j == 0 else 11 + 5 * (j - 1) + i
            phases = ("cal", "ver") if slot < 9 else ("ver",)
            for phase in phases:
                start = 0 if phase == "cal" else 200
                count = 199 if phase == "cal" else 200
                for replicate in range(start, start + count):
                    yield dict(slot=slot, phase=phase, truth=truth, variant=variant,
                               seed=SEED + 1000 * slot + replicate,
                               cv=phase == "ver" or slot < 5)


def fingerprinted_inputs():
    paths = (PROTOCOL, PROTOCOL_C, CODE_C, RECEIPT_C, SUMMARY_C, E.STAGE_A, O.STAGE_B, ROWS_R1, ROWS_C2, FIT,
             Path(__file__).resolve(), Path(E.__file__).resolve(), Path(O.__file__).resolve(),
             Path(E.__file__).with_name("eq8_hmi_r1_prechecks.py"))
    return {os.path.relpath(path): E.sha(path) for path in paths}


def verify_protocol_c():
    """C1 builds on the frozen C run: its receipt must still match the files, its META must bind the run to that
    receipt, and its summary must hold both levels with all paired replicates (Codex, 15/12)."""
    receipt_c = json.loads(RECEIPT_C.read_text())
    expected = sum(1 for _ in C.tasks())
    if expected != C_PAIRED:
        raise SystemExit("Protocol C1 refused: the frozen C schedule is not the 7991 paired replicates")
    # The full fingerprint set of the original verifier, recomputed on the current files (Codex, 15/12).
    if (receipt_c.get("stage") != "C" or receipt_c.get("seed_base") != C.SEED
            or receipt_c.get("paired_replicates") != expected or receipt_c.get("sha256") != C.fingerprinted_inputs()):
        raise SystemExit("Protocol C1 refused: the C receipt differs from the frozen C files")
    meta_c = json.loads((SUMMARY_C.parent / "META.json").read_text())
    if meta_c != dict(receipt_sha256=E.sha(RECEIPT_C), paired_replicates=expected):
        raise SystemExit("Protocol C1 refused: the C run is not bound to the C receipt")
    levels = json.loads(SUMMARY_C.read_text()).get("levels", {})
    if set(levels) != set(LEVELS) or any(levels[k]["power"]["n_replicates"] != expected for k in LEVELS):
        raise SystemExit("Protocol C1 refused: the C summary is incomplete")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("Protocol C1 refused: no freeze receipt with written approval")
    receipt = json.loads(RECEIPT.read_text())
    if (receipt.get("stage") != "C1" or not isinstance(receipt.get("approval"), str)
            or not receipt["approval"].strip() or receipt.get("sha256") != fingerprinted_inputs()
            or receipt.get("seed_base") != SEED or receipt.get("paired_replicates") != sum(1 for _ in tasks())):
        raise SystemExit("Protocol C1 refused: receipt or frozen fingerprints differ")
    verify_protocol_c()
    checked = O.gate()
    if not checked:
        raise SystemExit("Protocol C1 refused: stage B is invalid")
    return E.sha(RECEIPT)


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("Protocol C1 freeze requires the final amendment and Gianluca's written approval")
    if RECEIPT.exists():
        raise SystemExit("Protocol C1 receipt already exists")
    verify_protocol_c()
    O.gate()
    receipt = dict(stage="C1", approval=approval, sha256=fingerprinted_inputs(),
                   seed_base=SEED, paired_replicates=sum(1 for _ in tasks()))
    with RECEIPT.open("x") as handle:
        json.dump(receipt, handle, indent=2, allow_nan=False)
        handle.write("\n")


def observed_response(regions):
    # Read the released stage-B response, keyed by the original observation.
    keys = ["HARPNUM", "T_REC"]
    exported = pd.read_csv(ROWS_R1, usecols=keys + ["response_e_mm"])
    aligned = regions[keys].merge(exported, on=keys, how="left", validate="one_to_one")
    values = aligned.response_e_mm.to_numpy()
    if len(exported) != len(values) or not np.isfinite(values).all():
        raise ValueError("The stage-B R1 export differs from the frozen sample")
    return values


def verify_cells(generator):
    lv = generator.levels["C2"]
    source = generator.predictors["C2"]
    keys = ["cr", "hemisphere"]
    exported = pd.read_csv(ROWS_C2, usecols=keys + list(source.columns))
    expected = pd.DataFrame(dict(cr=lv.cr, hemisphere=lv.hemisphere))
    aligned = expected.merge(exported, on=keys, how="left", validate="one_to_one")
    if len(exported) != len(expected) or not np.allclose(
        aligned[source.columns].to_numpy(), source.to_numpy(), rtol=1e-12, atol=1e-14
    ):
        raise ValueError("The stage-B C2 export differs from the frozen predictors")


def moving_block_options(series, size=BLOCK_SIZE):
    """Keep N and S paired, and skip origins lacking a forward donor within the block."""
    for target_start in range(0, len(series), size):
        length = min(size, len(series) - target_start)
        target = slice(target_start, target_start + length)
        required = np.isfinite(series[target])
        options = []
        for start in range(len(series) - size + 1):
            donor = series[start:start + size].copy()
            for i in range(size - 2, -1, -1):
                donor[i] = np.where(np.isfinite(donor[i]), donor[i], donor[i + 1])
            if np.isfinite(donor[:length][required]).all():
                options.append(np.where(required, donor[:length], 0.0))
        if not options:
            raise ValueError(f"No paired moving block has donors for target position {target_start}")
        values = np.asarray(options)
        yield target, values - values.mean(axis=0)


class EmpiricalGenerator:
    def __init__(self, design, response):
        self.levels = design["lv"]
        self.raw = design["raw"]
        self.predictors = {k: v.predictors(self.raw) for k, v in self.levels.items()}
        lv = self.levels["R1"]
        P = self.predictors["R1"]
        self.reference = design["ref"]
        self.observed = response
        all_rows = np.ones(len(response), bool)
        t2, _ = E.u_columns(P)
        _, amplitude, beta = E.fit_denominator(t2[0][:, None], response, lv, all_rows)
        self.residual = response - (lv.C @ beta) / (1 + amplitude[0] * t2[0])

        h = pd.Categorical(lv.hemisphere, categories=["N", "S"]).codes
        self.cr = lv.cr - lv.cr.min()
        self.cell = (self.cr, h)
        index = 2 * self.cr + h
        n = (self.cr.max() + 1) * 2
        weights = np.bincount(index, weights=lv.w, minlength=n)
        sums = np.bincount(index, weights=lv.w * self.residual, minlength=n)
        self.cell_residual = np.divide(sums, weights, out=np.full(n, np.nan), where=weights > 0).reshape(-1, 2)
        self.within_residual = self.residual - self.cell_residual[self.cell]
        # C1: flux weights and cell index used to recentre the signed within-cell component.
        self.cell_index = index
        self.cell_weight = weights
        self.family, labels = pd.factorize(lv.regions.family_id)
        if (self.family < 0).any():
            raise ValueError("Missing family identifier in the frozen R1 sample")
        self.family_count = len(labels)
        self.blocks = list(moving_block_options(self.cell_residual))
        self.means = {}
        self.taus = {}
        a1 = (1 / .9 - 1) / (self.reference["T_med"] / E.T_SCALE)**2
        for truth in E.NULLS + E.DYNAMIC + E.OTHER:
            key = tuple(truth.items())
            denominator = E.truth_denominator(truth, P, self.reference)
            _, beta = E.sse_for(denominator, response, lv, all_rows)
            self.means[key] = (lv.C @ beta) / denominator
            self.taus[key] = E.tau_for(truth["delta"], a1, self.reference) if truth["kind"] == "M2" else None

    def draw(self, task):
        rng = np.random.default_rng(task["seed"])
        variant = task["variant"]
        n = len(self.cell_residual)
        if variant.get("cell_bootstrap") == "moving_blocks":
            cell = np.empty_like(self.cell_residual)
            for target, options in self.blocks:
                cell[target] = options[rng.integers(len(options))]
        else:
            length = variant.get("bandwidth", BANDWIDTH)
            kernel = np.ones(length) / np.sqrt(length)
            white = rng.normal(size=(n + length - 1, 2))
            draw = np.column_stack([np.convolve(white[:, h], kernel, "valid") for h in range(2)])
            cell = self.cell_residual * draw
        family_sign = rng.choice([-1, 1], size=self.family_count)
        response = self.means[tuple(task["truth"].items())] + cell[self.cell] + self.within(family_sign)
        predictors = self.predictors
        if variant.get("proxy_error"):
            sd, phi = E.ETA[variant["proxy_error"]]
            raw = {h: s + E.ar1(rng, len(s), sd, phi) for h, s in self.raw.items()}
            predictors = {k: v.predictors(raw) for k, v in self.levels.items()}
        for table in predictors.values():
            if not np.isfinite(table.to_numpy()).all():
                raise ValueError(f"Replica {task['seed']} changed the sample or has non-finite predictors")
        return response, predictors

    def within(self, family_sign):
        """Signed within-cell component, recentred so that its flux-weighted mean is zero in every cell (C1)."""
        signed = self.within_residual * family_sign[self.family]
        sums = np.bincount(self.cell_index, weights=self.levels["R1"].w * signed, minlength=len(self.cell_weight))
        means = np.divide(sums, self.cell_weight, out=np.zeros_like(sums), where=self.cell_weight > 0)
        return signed - means[self.cell_index]

    def run(self, task):
        response, predictors = self.draw(task)
        tau = self.taus[tuple(task["truth"].items())]
        return {level: E.procedure(lv.aggregate(response), lv, predictors[level], self.reference,
                                   with_cv=task["cv"], tau_true=tau) for level, lv in self.levels.items()}


def initialize():
    global STATE
    E.set_scale("sqrt")
    design = E.setup()
    STATE = EmpiricalGenerator(design, observed_response(design["regions"]))
    verify_cells(STATE)


def replicate(task):
    return task | {"levels": STATE.run(task)}


@contextmanager
def locked_output(out):
    out.mkdir(parents=True, exist_ok=True)
    with (out / ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("Protocol C1 output is already in use") from None
        yield


def read_replicates(path, complete=False):
    expected = {t["seed"]: t for t in tasks()}
    records = {}
    if path.exists():
        for line in path.read_text().splitlines():
            row = json.loads(line)
            seed = row["seed"]
            if (seed in records or seed not in expected or set(row["levels"]) != set(LEVELS)
                    or any(row[k] != value for k, value in expected[seed].items())):
                raise ValueError(f"Unexpected or duplicate paired record for seed {seed}")
            records[seed] = row
    if complete and records.keys() != expected.keys():
        raise ValueError(f"Protocol C has {len(records)}/{len(expected)} paired replicates")
    return records


def drop_truncated_tail(path):
    """A run killed while writing leaves one last line without its newline; drop it before resuming (C1)."""
    if not path.exists():
        return
    data = path.read_bytes()
    if data and not data.endswith(b"\n"):
        keep = data.rfind(b"\n") + 1
        print(f"Protocol C1: dropping a truncated last line of {len(data) - keep} bytes", flush=True)
        with path.open("r+b") as handle:
            handle.truncate(keep)


def power(out, receipt_hash, procs):
    path = out / "REPLICATES.jsonl"
    meta = out / "META.json"
    expected_meta = dict(receipt_sha256=receipt_hash, paired_replicates=sum(1 for _ in tasks()))
    if meta.exists():
        if json.loads(meta.read_text()) != expected_meta:
            raise ValueError("Power metadata does not match the current C receipt")
    elif path.exists():
        raise ValueError("Cannot resume replicates without their metadata")
    else:
        meta.write_text(json.dumps(expected_meta, indent=2) + "\n")
    drop_truncated_tail(path)
    done = read_replicates(path)
    pending = [t for t in tasks() if t["seed"] not in done]
    print(f"Protocol C1: {len(done)} complete; {len(pending)} to run", flush=True)
    if pending:
        with ProcessPoolExecutor(max_workers=procs, mp_context=multiprocessing.get_context("spawn"),
                                 initializer=initialize) as pool, path.open("a", buffering=1) as output:
            for i, row in enumerate(pool.map(replicate, pending), start=1):
                output.write(json.dumps(row, allow_nan=False) + "\n")
                if i % 100 == 0:
                    print(f"Protocol C1: {i}/{len(pending)} new paired replicates", flush=True)


def diagnostics(observed, reps):
    out = {}
    for model in ("M1", "M2"):
        out[model] = {}
        for name in STATS:
            values = [r["adequacy"][model][name] for r in reps]
            value = observed[model][name]
            finite = len(values) == 200 and all(v is not None and np.isfinite(v) for v in values)
            limits = ([float(np.quantile(values, .025, method="lower")),
                       float(np.quantile(values, .975, method="higher"))] if finite else None)
            within = bool(limits and value is not None and np.isfinite(value) and limits[0] <= value <= limits[1])
            out[model][name] = dict(observed=value, interval=limits, within=within)
    out["calibrated"] = all(out[m][s]["within"] for m in ("M1", "M2") for s in STATS)
    return out


def rehearse_observed(row):
    # Stage B suppresses the public point estimate. Recover the same grid
    # minimum from its released profile without fitting the responses again.
    fit = dict(row["fit"])
    profile = row["tau_profile"]
    if tuple(profile["grid_days"]) != E.TAU_GRID:
        raise ValueError("Observed tau grid differs from the frozen runner")
    fit["tau_profile"] = profile["values"]
    index = np.flatnonzero(np.asarray(profile["values"]) <= E.TIE)[0]
    fit["tau"] = E.TAU_GRID[index]
    fit["tau_defined"] = fit["a"] > E.BORDER and fit["tau"] > 0
    fit["margins"] = {float(k): v for k, v in fit["margins"].items()}
    return fit


def summary_for_level(records, level):
    by_level = [dict(slot=r["slot"], phase=r["phase"], seed=r["seed"], truth=r["truth"],
                     variant=r["variant"], **r["levels"][level]) for r in records.values()]
    # The frozen summarizer already implements decisions and Wilson intervals.
    # Adapt only its scenario schedule. Its legacy META check is replaced by C's
    # receipt and exact verification of the paired records.
    with tempfile.TemporaryDirectory() as folder, patch.multiple(E, VARIANTS=VARIANTS, tasks=tasks):
        destination = Path(folder)
        (destination / f"REPLICATES_{level}_sqrt.jsonl").write_text(
            "".join(json.dumps(r, allow_nan=False) + "\n" for r in by_level))
        return E.summarize(level, destination, allow_incomplete=True)


def summarize(out, receipt_hash):
    metadata = json.loads((out / "META.json").read_text())
    if metadata != dict(receipt_sha256=receipt_hash, paired_replicates=sum(1 for _ in tasks())):
        raise ValueError("Power metadata does not match the current C receipt")
    records = read_replicates(out / "REPLICATES.jsonl", complete=True)
    records = dict(sorted(records.items()))
    observed = json.loads(FIT.read_text())["A_primary"]
    protocol_c = json.loads(SUMMARY_C.read_text())["levels"]
    results = {}
    for level in LEVELS:
        power_summary = summary_for_level(records, level)
        fit = rehearse_observed(observed[level])
        m1 = [r["levels"][level] for r in records.values() if r["phase"] == "ver" and r["slot"] == 1]
        central = [r["levels"][level] for r in records.values() if r["phase"] == "ver" and r["slot"] < 9]
        reproduction = diagnostics(fit["adequacy"], m1)
        adequacy = O.adequacy_check(fit, central)
        calibrated = reproduction["calibrated"] and adequacy["calibrated"]
        verdict = O.verdicts(fit, power_summary, {"calibrated": calibrated})
        results[level] = dict(power=power_summary, stage_B=observed[level]["verdicts"],
                              protocol_C=protocol_c[level]["verdict_C"], reading_prefix=PREFIX,
                              reproduction=reproduction, adequacy=adequacy,
                              verdict_C1=verdict)
    temporary = out / "SUMMARY_C1.json.tmp"
    temporary.write_text(json.dumps(dict(status="post hoc, non cieco (emendamento C1)", levels=results),
                                    indent=2, allow_nan=False) + "\n")
    temporary.replace(out / "SUMMARY_C1.json")


def within_of(generator, task):
    """Recompute the within-cell draw of a task with the same random stream as draw() (self-test only)."""
    rng = np.random.default_rng(task["seed"])
    if task["variant"].get("cell_bootstrap") == "moving_blocks":
        for _, options in generator.blocks:
            rng.integers(len(options))
    else:
        rng.normal(size=(len(generator.cell_residual) + task["variant"].get("bandwidth", BANDWIDTH) - 1, 2))
    return generator.within(rng.choice([-1, 1], size=generator.family_count))


def selftest():
    design = E.setup()
    rng = np.random.default_rng(26)
    y = E.simulate(rng, design["regions"], design["raw"], design["Pstar"], E.DYNAMIC[2], {}, design["ref"])[0]
    generator = EmpiricalGenerator(design, y)
    schedule = list(tasks())
    assert len(schedule) == len({t["seed"] for t in schedule}) == 7991
    assert all(np.allclose(x.mean(axis=0), 0) for _, x in generator.blocks)
    for variant in [{}, *VARIANTS]:
        task = schedule[0] | {"variant": variant}
        response, predictors = generator.draw(task)
        assert np.array_equal(response, generator.draw(task)[0])
        assert len(response) == 1938 and len(predictors["C2"]) == 255
        assert np.isfinite(response).all()
    # C1: the within-cell component has zero flux-weighted mean in every R1 cell, so the C2
    # response is exactly the mean plus the perturbed cell component.
    sign = np.random.default_rng(1).choice([-1, 1], size=generator.family_count)
    within = generator.within(sign)
    lv = generator.levels["R1"]
    cell_sums = np.bincount(generator.cell_index, weights=lv.w * within, minlength=len(generator.cell_weight))
    assert np.allclose(cell_sums, 0, atol=1e-9 * np.abs(lv.w * within).sum())
    c2 = generator.levels["C2"]
    assert np.allclose(c2.aggregate(within), 0, atol=1e-9 * np.abs(within).max())
    key = tuple(schedule[0]["truth"].items())
    response, _ = generator.draw(schedule[0])
    cell_part = response - generator.means[key] - within_of(generator, schedule[0])
    assert np.allclose(c2.aggregate(response - generator.means[key]), c2.aggregate(cell_part))
    truncated = Path(tempfile.mkdtemp()) / "REPLICATES.jsonl"
    truncated.write_text('{"a": 1}\n{"b": ')
    drop_truncated_tail(truncated)
    assert truncated.read_text() == '{"a": 1}\n'
    results = generator.run(schedule[5 * 399])
    assert set(results) == set(LEVELS)
    assert all(np.isfinite(v["tau_true_profile"]) and "detect" not in v for v in results.values())
    v = {m: {"sd_cell": 1.0, "ar1_cell": 0.1} for m in ("M1", "M2")}
    assert diagnostics(v, [{"adequacy": v}] * 200)["calibrated"]
    assert not diagnostics(v, [{"adequacy": v}] * 199)["calibrated"]
    print("Protocol C1 self-test passed (synthetic responses only)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("selftest", "freeze-c1", "power", "summary"))
    parser.add_argument("--approval", default="")
    parser.add_argument("--out", type=Path, default=E.OUT / "PROTOCOL_C1")
    parser.add_argument("--procs", type=int, default=12)
    args = parser.parse_args()
    E.set_scale("sqrt")
    if args.mode == "selftest":
        selftest()
    elif args.mode == "freeze-c1":
        freeze(args.approval)
    else:
        receipt_hash = verify_receipt()
        with locked_output(args.out):
            if args.mode == "power":
                power(args.out, receipt_hash, args.procs)
            else:
                summarize(args.out, receipt_hash)


if __name__ == "__main__":
    main()
