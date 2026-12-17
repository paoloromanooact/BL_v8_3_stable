"""Riconteggio del test 5 (nota § 7.5, eq. 23 prima forma, § 11 previsione 5)."""
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from astropy.io import fits
import numpy as np
import pandas as pd
from scipy.special import logsumexp


OUT = Path(__file__).resolve().parent
RUN = Path("results/EQ8_C_EXTENDED")
MDI = Path("/storage/shared/gianluca/MDI_synoptic_Mr_unfilled")
BLOCK = 26
N_BOOT = 2000


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def verified(path, expected):
    if digest(path) != expected:
        raise ValueError(f"SHA-256 discordante: {path}")
    return path


def cycle_probabilities(latitude):
    weights = np.array([0.5, 0.5])
    means = np.array([10., 25.])
    sigma = np.full(2, 5.)
    previous = -np.inf
    for _ in range(500):
        log_density = np.log(weights / sigma) - ((latitude[:, None] - means) / sigma)**2 / 2
        norm = logsumexp(log_density, axis=1)
        prob = np.exp(log_density - norm[:, None])
        counts = prob.sum(axis=0)
        weights = counts / len(latitude)
        means = latitude @ prob / counts
        sigma = np.maximum(0.5, np.sqrt(np.sum(prob * (latitude[:, None] - means)**2, axis=0) / counts))
        score = norm.sum()
        if abs(score - previous) < 1e-9:
            break
        previous = score
    old, new = np.argsort(means)
    if weights.min() < 0.05 or means[old] > 12 or means[new] < 18 or means[new] - means[old] < 8:
        return None
    log_density = np.log(weights / sigma) - ((latitude[:, None] - means) / sigma)**2 / 2
    return np.exp(log_density[:, new] - logsumexp(log_density, axis=1))


def catalog(path):
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    columns = dict(A="cr", B="label", G="lat", H="lon", K="pos", L="neg")
    with ZipFile(path) as book:
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.iter(ns + "row"):
        if int(row.attrib["r"]) <= 2:
            continue
        values = {}
        for cell in row:
            column = cell.attrib["r"].rstrip("0123456789")
            if column in columns:
                values[columns[column]] = float(cell.findtext(ns + "v"))
        rows.append(values)
    frame = pd.DataFrame(rows).sort_values(["cr", "label"])
    assert not frame.duplicated(["cr", "label"]).any()
    frame = frame[frame.cr <= 2303].copy()
    jd = 2398140.2270 + 27.2752316 * (frame.cr + 1 - frame.lon / 360)
    frame["date"] = pd.to_datetime(jd - 2440587.5, unit="D")
    frame = frame[frame.date >= "1996-08-01"].copy()
    frame["is23"] = frame.date < "2008-12-01"
    # Per il primario conta soltanto la frontiera 23/24.
    edges = list(pd.date_range("2006-07-01", "2010-07-01", freq="6MS"))
    groups = [frame.index[(frame.date >= start) & (frame.date < end)]
              for start, end in zip(edges, edges[1:])]
    while len(groups) > 1 and min(map(len, groups)) < 15:
        smallest = min(range(len(groups)), key=lambda i: len(groups[i]))
        neighbors = range(max(0, smallest - 1), min(len(groups), smallest + 2))
        neighbor = min((i for i in neighbors if i != smallest), key=lambda i: len(groups[i]))
        first, last = sorted((smallest, neighbor))
        groups[first:last + 1] = [groups[first].append(groups[last])]
    for group in groups:
        if len(group) >= 15:
            probability = cycle_probabilities(frame.loc[group, "lat"].abs().to_numpy())
            if probability is not None:
                frame.loc[group, "is23"] = probability <= 0.2
    frame["phi"] = (frame.pos + frame.neg.abs()) / 1.36
    frame["hemisphere"] = np.where(frame.lat >= 0, "N", "S")
    return frame[frame.cr <= 2096]


def polar_moments(hashes):
    moments = {}
    sin_min, sin_max = np.sin(np.deg2rad([60, 75]))
    for name, sha in hashes.items():
        path = verified(MDI / name, sha)
        with fits.open(path) as hdus:
            hdu, = [hdu for hdu in hdus if hdu.is_image and hdu.header.get("NAXIS") == 2]
            hdr = hdu.header
            cr = int(name.split(".")[2])
            assert hdr["CAR_ROT"] == cr
            assert hdr["CTYPE2"] == "CRLT-CEA" and hdr["CUNIT2"].lower() == "sine latitude"
            assert hdr["BUNIT"].strip().lower() == "mx/cm^2"
            image = hdu.data
            mu = hdr["CRVAL2"] + hdr["CDELT2"] * (np.arange(1, image.shape[0] + 1) - hdr["CRPIX2"])
            for hemisphere, sign in (("N", 1), ("S", -1)):
                rows = (sign * mu >= sin_min) & (sign * mu <= sin_max)
                band = image[rows]
                finite = np.isfinite(band)
                field = np.where(finite, band, 0).sum(axis=1, dtype=float)
                moments[cr, hemisphere] = (
                    3 * (field @ mu[rows]) / (image.size * finite.mean())
                    if finite.mean() >= 0.95 else np.nan
                )
    return pd.Series(moments).unstack().reindex(range(1909, 2105))


def make_cells(regions, predictors, moments, present, lag):
    averaged = moments.rolling(7, center=True, min_periods=5).mean()
    rows = []
    for hemisphere in "NS":
        source = regions[regions.hemisphere == hemisphere]
        for k in range(1916, min(2093, 2101 - lag) + 1):
            window = source[source.cr.between(k - 3, k + 3)]
            if len(window) < 3 or not window.is23.all():
                continue
            if not present.issuperset(range(k - 3, k + lag + 4)):
                continue
            phi = float(window.phi.sum())
            t, rate = predictors.loc[(k, hemisphere), ["T", "Tdot_per_day"]]
            d0, d1 = averaged.loc[[k, k + lag], hemisphere]
            if phi > 0 and np.isfinite([t, rate, d0, d1]).all():
                rows.append(dict(k=k, hemisphere=hemisphere, cycle=23, n_regions=len(window),
                                 phi_sum_mx=phi, T=t, abs_rate=abs(rate), d0_g=d0, d1_g=d1,
                                 yp=(d0 - d1) * 1e22 / phi, lag_cr=lag))
    return pd.DataFrame(rows)


def fit(cells, seed):
    k, y = cells.k.to_numpy(), cells.yp.to_numpy()
    t = cells["T"].to_numpy()
    x = np.column_stack((cells.hemisphere == "N", cells.hemisphere == "S", t, t**2, cells.abs_rate))
    flux = cells.phi_sum_mx.to_numpy()
    weights = flux / flux.mean()
    root = np.sqrt(weights)
    x0 = x[:, :-1]
    baseline = x0 @ np.linalg.lstsq(x0 * root[:, None], y * root, rcond=1e-15)[0]

    # Regressione pesata su una base ortonormale ottenuta dalla SVD.
    def gamma_weights(w):
        root_w = np.sqrt(w)
        u, s, vt = np.linalg.svd(x * root_w[:, None], full_matrices=False)
        usable = s > s.max() * 1e-15
        return ((vt[usable, -1] / s[usable]) @ u[:, usable].T) * root_w

    span = int(k.max() - k.min() + 1)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, span - BLOCK + 1, (N_BOOT, (span + BLOCK - 1) // BLOCK))
    calendars = (starts[:, :, None] + np.arange(BLOCK)).reshape(N_BOOT, -1)[:, :span]
    frequency = np.array([np.bincount(crs, minlength=span) for crs in calendars])[:, k - k.min()]
    boot_w = frequency * weights
    boot_gamma = np.array([gamma_weights(w) for w in boot_w])
    point = gamma_weights(weights)
    return dict(y=y, k=k, point=point, boot_gamma=boot_gamma,
                boot_mean=boot_w / boot_w.sum(axis=1, keepdims=True),
                baseline=baseline, residual=y - baseline, mean=np.average(y, weights=weights))


def interval(values, axis=None):
    return np.percentile(values, [2.5, 97.5], axis=axis)


def wilson(success, total):
    z = 1.959964
    p = success / total
    center = p + z**2 / (2 * total)
    half = z * np.sqrt((p * (1 - p) + z**2 / (4 * total)) / total)
    return ((center + np.array([-half, half])) / (1 + z**2 / total)).tolist()


def simulate(a, b, seed, slope, rates):
    low_cr = min(a["k"].min(), b["k"].min())
    high_cr = max(a["k"].max(), b["k"].max())
    multiplier = np.array([
        np.convolve(np.random.default_rng(seed + r).standard_normal(high_cr - low_cr + BLOCK),
                    np.full(BLOCK, 1 / np.sqrt(BLOCK)), mode="valid")
        for r in range(1000)
    ])
    y13, y26 = [
        f["baseline"] + f["residual"] * multiplier[:, f["k"] - low_cr] + slope * rate
        for f, rate in zip((a, b), rates)
    ]
    lower, upper = interval(y13 @ a["boot_gamma"].T, axis=1)
    less = int(np.sum((upper < 0) & (y26 @ b["point"] < 0)))
    greater = int(np.sum(lower > 0))
    return dict(n=1000, minore=less, maggiore=greater, indeciso=1000 - less - greater)


def main():
    receipt = RUN / "FREEZE_C_EXTENDED.json"
    run = json.loads((RUN / "RUN_RECEIPT_C_EXTENDED.json").read_text())
    verified(receipt, run["freeze_receipt_sha256"])
    freeze = json.loads(receipt.read_text())
    hashes, seeds = freeze["sha256"], freeze["seeds"]
    sources = [name for name in hashes if name.endswith((".xlsx", "PREDICTORS_MDI_HMI.csv", "PROTOCOL_EQ8_C_EXTENDED.md"))]
    for name in sources:
        verified(Path(name), hashes[name])
    for name, sha in run["products"].items():
        verified(RUN / name, sha)

    maps = {name: sha for name, sha in hashes.items() if name.startswith("mdi.synoptic_mr_96m.")}
    moments = polar_moments(maps)
    present = {int(name.split(".")[2]) for name in maps}
    regions = catalog(Path(next(name for name in sources if name.endswith(".xlsx"))))
    predictors = pd.read_csv(next(name for name in sources if name.endswith(".csv"))).set_index(["cr", "hemisphere"])
    cells = {lag: make_cells(regions, predictors, moments, present, lag) for lag in (13, 26)}

    # Confronto riga per riga dopo la ricostruzione dagli ingressi.
    original = pd.read_csv(RUN / "YIELD_CELLS_PRIMARY.csv")
    comparison = {}
    results = {}
    for lag, table in cells.items():
        ref = original[original.lag_cr == lag].reset_index(drop=True)
        for column in ("k", "hemisphere", "cycle", "n_regions"):
            np.testing.assert_array_equal(table[column], ref[column])
        for column in ("phi_sum_mx", "T", "abs_rate", "d0_g", "d1_g", "yp"):
            np.testing.assert_allclose(table[column], ref[column], rtol=2e-12, atol=1e-14)
        comparison[str(lag)] = float(np.max(np.abs(table.yp - ref.yp)))
        results[lag] = fit(table, seeds["boot"] + lag)

    a, b = results[13], results[26]
    rates = [table.abs_rate.to_numpy() for table in cells.values()]
    null = simulate(a, b, seeds["gen"], 0, rates)
    directionals = null["minore"] + null["maggiore"]
    ci_mean = interval(a["boot_mean"] @ a["y"])
    sd = np.std(rates[0], ddof=1)
    assert ci_mean[0] > 0
    power = simulate(a, b, seeds["gen"] + 1000, -0.2 * a["mean"] / sd, rates)

    report = {
        "nota": "§ 7.5 eq. (23), prima forma, e § 11 previsione 5",
        "ricevuta_sha256": run["freeze_receipt_sha256"],
        "sha256_verificati": dict(FITS_MDI=len(maps), altri_ingressi=sources, prodotti=list(run["products"])),
        "metodo": "Ricostruzione da FITS MDI, ARISE e predittori congelati, WLS-SVD, bootstrap per molteplicità di CR.",
        "Y_P_unita": "G per 10^22 Mx",
        "Y_P_colonne": ["k", "emisfero", "Y_P"],
        "bootstrap": dict(blocco_CR=BLOCK, repliche=N_BOOT, percentili=[2.5, 97.5]),
    }
    for lag, table in cells.items():
        f = results[lag]
        report[f"lag_{lag}"] = dict(
            celle=dict(totale=len(table), **table.hemisphere.value_counts().to_dict()),
            seme_bootstrap=seeds["boot"] + lag,
            gamma=float(f["point"] @ f["y"]),
            gamma_IC95=interval(f["boot_gamma"] @ f["y"]).tolist(),
            Y_P_media_pesata=f["mean"], Y_P_media_IC95=interval(f["boot_mean"] @ f["y"]).tolist(),
            Y_P_max_differenza_assoluta_csv=comparison[str(lag)],
        )
        report[f"Y_P_lag_{lag}"] = list(table[["k", "hemisphere", "yp"]].itertuples(index=False, name=None))
    report.update(gamma_star_13=report["lag_13"]["gamma"] * sd / a["mean"],
                  nulla=dict(**null, seme_base=seeds["gen"], r=[0, 999], direzionali=directionals,
                             soglia_massima=62, Wilson95=wilson(directionals, 1000)),
                  potenza_meno_20=dict(**power, seme_base=seeds["gen"] + 1000, frazione=power["minore"] / 1000,
                                       Wilson95=wilson(power["minore"], 1000)),
                  lettura="non calibrato" if directionals > 62 else "calibrato")
    entries = [f"  {json.dumps(key)}: {json.dumps(value, ensure_ascii=False, allow_nan=False)}"
               for key, value in report.items()]
    (OUT / "RICONTEGGIO_CODEX_C_ESTESO.json").write_text("{\n" + ",\n".join(entries) + "\n}\n")


if __name__ == "__main__":
    main()
