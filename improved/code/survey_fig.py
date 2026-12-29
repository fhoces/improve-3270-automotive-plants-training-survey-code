"""Steps behind Figures 1 and 2 of Krzywdzinski (2017), written from the paper.

The author's survey file is unpublished. These functions were tested on made-up files only.
Every open choice is read from settings.json (see the "place" of each entry).
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

REQUIRED = ["Plant_id", "Country", "Automation"]


def load_settings(path=None):
    path = Path(path) if path else Path(__file__).with_name("settings.json")
    raw = json.loads(path.read_text())
    return {k: v["value"] for k, v in raw.items()}


def read_survey(path):
    """Read the plant-level file. Codes are kept as numbers; value labels are not used."""
    path = Path(path)
    if path.suffix.lower() == ".dta":
        df = pd.read_stata(path, convert_categoricals=False)
    elif path.suffix.lower() == ".csv":
        df = pd.read_csv(path, keep_default_na=True, na_values=[""])
    else:
        raise SystemExit(f"STOP: unknown file type {path.name}")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise SystemExit(f"STOP: columns missing in {path.name}: {missing}")
    return df


def find_survey(inputs_dir, settings):
    for name in settings["survey_file"]:
        p = Path(inputs_dir) / name
        if p.exists():
            return p
    raise SystemExit(
        f"STOP: no survey file in {inputs_dir} (looked for {settings['survey_file']}). "
        "The author's file is unpublished; see the report, section 7.")


def assign_region(df, settings):
    rmap = {int(k): v for k, v in settings["region_map"].items()}
    country = pd.to_numeric(df["Country"], errors="coerce")
    bad = country.notna() & ~country.isin(list(rmap))
    if bad.any():
        raise SystemExit(f"STOP: Country codes not in region_map: {sorted(country[bad].unique())}")
    return country.map(rmap)


def select_automated(df, settings):
    """Keep plants whose automation answer is in the kept codes; a blank answer is not kept."""
    auto = pd.to_numeric(df["Automation"], errors="coerce")
    keep = auto.isin(settings["automation_codes_kept"])
    out = df.loc[keep].copy()
    out["region"] = assign_region(out, settings)
    return out


def outcome_codes(sel, var, settings):
    """Band codes of one outcome by region, blanks dropped for this variable only."""
    if var not in sel.columns:
        raise SystemExit(f"STOP: outcome column {var} missing")
    x = pd.to_numeric(sel[var], errors="coerce")
    valid = set(settings["valid_bands"])
    bad = x.notna() & ~x.isin(valid)
    if bad.any():
        raise SystemExit(f"STOP: {var} has codes outside {sorted(valid)}: {sorted(x[bad].unique())}")
    keep = x.notna()
    res = {}
    for region in ["Germany", "CEE"]:
        m = keep & (sel["region"] == region)
        res[region] = x[m].astype(int).to_numpy()
    return res


def distribution(codes, settings):
    """Share of plants (percent) in each band, over plants with an answer."""
    bands = settings["valid_bands"]
    n = len(codes)
    counts = {b: int((codes == b).sum()) for b in bands}
    shares = {b: (100.0 * counts[b] / n if n else float("nan")) for b in bands}
    return n, counts, shares


def median_band(codes, rule):
    v = np.sort(np.asarray(codes))
    n = len(v)
    if n == 0:
        return float("nan")
    if rule == "lower":
        return float(v[(n - 1) // 2])
    if rule == "upper":
        return float(v[n // 2])
    if rule == "stata_p50":
        if n % 2 == 1:
            return float(v[n // 2])
        return (v[n // 2 - 1] + v[n // 2]) / 2.0
    raise SystemExit(f"STOP: unknown median_rule {rule}")


def median_label(m, settings):
    lab = settings["band_labels"]
    if m != m:
        return "no answers"
    if float(m).is_integer():
        return lab[str(int(m))]
    lo, hi = int(math.floor(m)), int(math.ceil(m))
    return f"between {lab[str(lo)]} and {lab[str(hi)]}"


def _midranks(pooled):
    order = np.argsort(pooled, kind="mergesort")
    ranks = np.empty(len(pooled), dtype=float)
    s = pooled[order]
    i = 0
    ties = []
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j + 2) / 2.0
        ties.append(j - i + 1)
        i = j + 1
    return ranks, np.array(ties, dtype=float)


def _norm_two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def mann_whitney(a, b, variant):
    """Two-sided Mann-Whitney (Wilcoxon rank-sum) test of group a against group b.

    normal_ties: Stata ranksum (normal approximation, variance corrected for ties, no continuity correction).
    normal_ties_continuity: the same with a continuity correction of 0.5.
    exact: the permutation distribution of the rank sum with ties (midranks), two-sided as
           P(|T - E| >= |t - E|).
    """
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    n1, n2 = len(a), len(b)
    N = n1 + n2
    pooled = np.concatenate([a, b])
    ranks, ties = _midranks(pooled)
    T = ranks[:n1].sum()
    E = n1 * (N + 1) / 2.0
    var = n1 * n2 * (N + 1) / 12.0 - n1 * n2 * float((ties ** 3 - ties).sum()) / (12.0 * N * (N - 1))
    if variant in ("normal_ties", "normal_ties_continuity"):
        d = abs(T - E)
        if variant == "normal_ties_continuity":
            d = max(d - 0.5, 0.0)
        z = d / math.sqrt(var)
        return {"T": T, "E": E, "var": var, "z": math.copysign(z, T - E), "p": _norm_two_sided(z)}
    if variant == "exact":
        r2 = np.rint(ranks * 2).astype(int)  # midranks are multiples of 0.5
        smax = int(r2.sum())
        dp = np.zeros((n1 + 1, smax + 1))
        dp[0, 0] = 1.0
        for v in r2:
            dp[1:, v:] = dp[1:, v:] + dp[:-1, : smax + 1 - v]
        dist = dp[n1]
        total = dist.sum()
        sums = np.arange(smax + 1) / 2.0
        dev = abs(T - E)
        p = dist[np.abs(sums - E) >= dev - 1e-9].sum() / total
        return {"T": T, "E": E, "var": var, "z": float("nan"), "p": float(min(p, 1.0))}
    raise SystemExit(f"STOP: unknown mw_test {variant}")


def figure(sel, var, settings):
    codes = outcome_codes(sel, var, settings)
    out = {"variable": var, "regions": {}}
    for region, c in codes.items():
        n, counts, shares = distribution(c, settings)
        m = median_band(c, settings["median_rule"])
        out["regions"][region] = {"n": n, "counts": counts, "shares": shares,
                                  "median": m, "median_label": median_label(m, settings)}
    out["mann_whitney"] = mann_whitney(codes["Germany"], codes["CEE"], settings["mw_test"])
    return out


def respondents(df, settings):
    """Counts of respondents by region before the automation cut (for the real-data gate)."""
    reg = assign_region(df, settings)
    sel = select_automated(df, settings)
    return {"respondents": reg.value_counts().to_dict(), "selected": sel["region"].value_counts().to_dict()}
