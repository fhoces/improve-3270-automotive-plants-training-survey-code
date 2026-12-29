"""Made-up plant-level survey files shaped like the one the paper describes (Table 2, p. 255; pp. 253-254).

Nothing here comes from the paper's results: group sizes are drawn at random from ranges that hold no printed count of the same region,
and every answer distribution is drawn from a flat Dirichlet. The files mean nothing.

Usage: python3 test/make_fake.py <out folder> [--seed N] [--format csv|dta]
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

def draw_size(rng, lo, hi):
    return int(rng.integers(lo, hi + 1))


def make(seed=1):
    rng = np.random.default_rng(seed)
    n_de = draw_size(rng, 150, 190)
    n_cee = draw_size(rng, 130, 170)
    cee_country = rng.choice([2, 3, 4, 5], size=n_cee, p=rng.dirichlet(np.ones(4)))
    country = np.concatenate([np.ones(n_de, dtype=int), cee_country])
    n = len(country)
    auto = np.empty(n)
    for grp in (country == 1, country != 1):
        auto[grp] = rng.choice([1, 2, 3, 4, 5], size=grp.sum(), p=rng.dirichlet(np.ones(5)))
    df = pd.DataFrame({"Plant_id": rng.permutation(np.arange(1001, 1001 + n)), "Country": country, "Automation": auto})

    def bands(k, grp):
        out = np.empty(n)
        for g in grp:
            out[g] = rng.choice(np.arange(1, k + 1), size=g.sum(), p=rng.dirichlet(np.ones(k)))
        return out

    # answers depend on region and on automation so that a wrong cut or a wrong region changes the result
    cells = [(country == 1) & (auto <= 2), (country == 1) & (auto > 2), (country != 1) & (auto <= 2), (country != 1) & (auto > 2)]
    df["Share_1week_jobs"] = bands(5, cells)
    df["Share_6months_jobs"] = bands(5, cells)
    df["Share_vet_jobs"] = bands(5, cells)
    df["Share_fixed"] = bands(7, cells)
    df["Share_agency"] = bands(7, cells)
    df["Labor_turnover"] = np.round(rng.gamma(2.0, 3.0, n), 1)
    df["Org_degree"] = np.round(rng.uniform(0, 100, n), 1)
    df["Lead_plant"] = rng.choice([1, 2, 3], size=n)
    # blanks at random in every variable, including the automation answer
    for c in df.columns[2:]:
        m = rng.random(n) < rng.uniform(0.01, 0.08)
        df.loc[m, c] = np.nan
    # the real file's row order is unknown: shuffle
    return df.sample(frac=1.0, random_state=seed).reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--format", default="csv", choices=["csv", "dta"])
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    df = make(a.seed)
    if a.format == "csv":
        df.to_csv(out / "survey.csv", index=False)
    else:
        df.to_stata(out / "survey.dta", write_index=False)
    print(f"made-up file, seed {a.seed}: {len(df)} plants")


if __name__ == "__main__":
    main()
