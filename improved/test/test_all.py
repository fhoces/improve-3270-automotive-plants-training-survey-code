"""Checks of the code behind Figures 1 and 2 (Krzywdzinski 2017). See log/frozen.txt, section CHECKS.

Usage: python3 test/test_all.py [--code <code folder>] [--out <folder for checks.txt>] [--real <folder with the authors' file>]
Exit status 1 when any check fails.
"""
import argparse
import csv
import importlib.util
import json
import math
import statistics
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_fake  # noqa: E402

RESULTS = []


def check(name, ok, ours, target):
    RESULTS.append((name, bool(ok), ours, target))


def load_code(code_dir):
    spec = importlib.util.spec_from_file_location("survey_fig", Path(code_dir) / "survey_fig.py")
    sf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sf)
    spec2 = importlib.util.spec_from_file_location("run_all", Path(code_dir) / "run_all.py")
    sys.modules["survey_fig"] = sf
    ra = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(ra)
    return sf, ra


def match_rule(ours, target, digits):
    """Within 4 percent, same sign, and rounds to the printed digits (frozen rule, full form)."""
    band = abs(ours - target) <= 0.04 * abs(target) and (ours > 0) == (target > 0)
    rounds = round(ours, digits) == round(target, digits)
    return band and rounds


# ---------- C1: our test step and median on the answers rebuilt from the printed shares ----------
def rebuild_counts(shares):
    for n in range(1, 400):
        c = [int(round(s * n / 100.0)) for s in shares]
        # within 0.06 of every printed share (frozen note, line added after the first run): one printed bar sums to 100.0
        # by rounding the largest remainder up, so plain rounding misses it by one unit of the last digit
        if sum(c) == n and all(abs(100.0 * ci / n - s) <= 0.06 for ci, s in zip(c, shares)):
            return c
    return None


def c1(sf, settings, targets):
    for fig in ("figure1", "figure2"):
        t = targets[fig]
        arrays = {}
        for region in ("Germany", "CEE"):
            c = rebuild_counts(t["shares"][region])
            check(f"C1 {fig} {region}: counts rebuilt from printed shares", c is not None, c, t["shares"][region])
            arrays[region] = np.repeat(np.arange(1, 6), c)
            n, counts, shares = sf.distribution(arrays[region], settings)
            ours = [round(shares[b], 2) for b in settings["valid_bands"]]
            ok = all(abs(o - p) <= 0.06 for o, p in zip(ours, t["shares"][region]))
            check(f"C1 {fig} {region}: our shares on rebuilt answers (within 0.06)", ok, ours, t["shares"][region])
            m = sf.median_band(arrays[region], settings["median_rule"])
            check(f"C1 {fig} {region}: median band", m == t["median_band"][region], m, t["median_band"][region])
        tot = len(arrays["Germany"]) + len(arrays["CEE"])
        check(f"C1 {fig}: plants with an answer equal Table 2 Obs", tot == t["obs_table2"], tot, t["obs_table2"])
        mw = sf.mann_whitney(arrays["Germany"], arrays["CEE"], settings["mw_test"])
        check(f"C1 {fig}: Mann-Whitney p ({settings['mw_test']}), printed {t['place']}",
              match_rule(mw["p"], t["p"], t["p_digits"]), round(mw["p"], 6), t["p"])
    return arrays


# ---------- C2: hand-made fixture ----------
FIXTURE = """Plant_id,Country,Automation,Share_1week_jobs,Share_6months_jobs,Share_vet_jobs,Share_fixed,Share_agency,Labor_turnover,Org_degree,Lead_plant
11,1,1,1,2,4,1,2,3.0,50,1
12,1,2,1,2,3,2,1,2.0,60,2
13,1,1,2,3,3,1,1,1.0,40,1
14,1,2,1,1,5,1,3,4.0,70,3
15,1,2,,2,2,1,1,2.5,55,2
16,1,3,5,5,1,6,7,9.0,10,3
17,1,4,5,5,1,7,7,8.0,20,3
18,1,,5,5,1,7,7,8.0,20,3
19,1,1,3,2,,2,2,3.5,45,1
21,2,1,3,3,1,3,4,10.0,30,2
22,2,2,4,3,1,4,3,12.0,25,2
23,3,1,3,4,2,3,2,9.0,35,1
24,3,2,5,4,1,5,6,11.0,15,3
25,4,2,2,3,1,2,2,7.0,40,2
26,5,1,4,3,,4,5,13.0,20,2
27,5,2,3,2,1,3,3,8.0,30,1
28,5,3,1,1,5,1,1,2.0,90,1
"""
# Worked out by hand from the rows above (automation 1-2 kept; Hungary = 5 is CEE; blanks dropped per variable):
FIXTURE_EXPECTED = {
    "figure1": {"Germany": {"n": 5, "counts": [3, 1, 1, 0, 0], "median": 1.0},
                "CEE": {"n": 7, "counts": [0, 1, 3, 2, 1], "median": 3.0}},
    "figure2": {"Germany": {"n": 5, "counts": [0, 1, 2, 1, 1], "median": 3.0},
                "CEE": {"n": 6, "counts": [5, 1, 0, 0, 0], "median": 1.0}},
}


def c2(sf, ra, settings):
    with tempfile.TemporaryDirectory() as d:
        Path(d, "survey.csv").write_text(FIXTURE)
        res = ra.main([d, "--out", str(Path(d) / "out")])
        for fig, exp in FIXTURE_EXPECTED.items():
            f = res["figures"][fig]
            for region, e in exp.items():
                r = f["regions"][region]
                got = [r["counts"][b] for b in settings["valid_bands"]]
                check(f"C2 fixture {fig} {region}: n", r["n"] == e["n"], r["n"], e["n"])
                check(f"C2 fixture {fig} {region}: counts by band", got == e["counts"], got, e["counts"])
                check(f"C2 fixture {fig} {region}: median", r["median"] == e["median"], r["median"], e["median"])
                sh = [round(r["shares"][b], 4) for b in settings["valid_bands"]]
                want = [round(100.0 * x / e["n"], 4) for x in e["counts"]]
                check(f"C2 fixture {fig} {region}: shares over plants with an answer", sh == want, sh, want)
            a = np.repeat(np.arange(1, 6), exp["Germany"]["counts"])
            b = np.repeat(np.arange(1, 6), exp["CEE"]["counts"])
            sp = mannwhitneyu(a, b, use_continuity=False, method="asymptotic").pvalue
            check(f"C2 fixture {fig}: Mann-Whitney p against scipy", math.isclose(f["mann_whitney"]["p"], sp, rel_tol=1e-9),
                  round(f["mann_whitney"]["p"], 8), round(sp, 8))
    # median between two bands
    for rule, want in (("stata_p50", 1.5), ("lower", 1.0), ("upper", 2.0)):
        m = sf.median_band(np.array([2, 1, 2, 1]), rule)
        check(f"C2 median rule {rule} on 1,1,2,2", m == want, m, want)
    lab = sf.median_label(1.5, settings)
    check("C2 median label between bands", lab == "between 0-19% and 20-39%", lab, "between 0-19% and 20-39%")


# ---------- C3: made-up full files against a second implementation written with plain loops ----------
def independent(csv_path, var):
    """Frozen defaults written again without pandas: automation 1 or 2, Country 1 = Germany, 2-5 = CEE."""
    vals = {"Germany": [], "CEE": []}
    with open(csv_path, newline="") as fh:
        for row in csv.DictReader(fh):
            if row["Automation"] in ("", None):
                continue
            if float(row["Automation"]) not in (1.0, 2.0):
                continue
            if row[var] == "":
                continue
            region = "Germany" if float(row["Country"]) == 1.0 else "CEE"
            vals[region].append(int(float(row[var])))
    out = {}
    for region, v in vals.items():
        out[region] = {"n": len(v), "counts": [v.count(b) for b in range(1, 6)], "median": float(statistics.median(v))}
    out["p"] = mannwhitneyu(vals["Germany"], vals["CEE"], use_continuity=False, method="asymptotic").pvalue
    return out


def c3(sf, ra, settings, seeds=(1, 2, 3)):
    for seed in seeds:
        with tempfile.TemporaryDirectory() as d:
            df = make_fake.make(seed)
            df.to_csv(Path(d, "survey.csv"), index=False)
            res = ra.main([d, "--out", str(Path(d) / "out")])
            for fig, var in settings["outcomes"].items():
                ind = independent(Path(d, "survey.csv"), var)
                f = res["figures"][fig]
                for region in ("Germany", "CEE"):
                    r = f["regions"][region]
                    got = (r["n"], [r["counts"][b] for b in settings["valid_bands"]], r["median"])
                    want = (ind[region]["n"], ind[region]["counts"], ind[region]["median"])
                    check(f"C3 made-up seed {seed} {fig} {region}: n, counts, median", got == want, got, want)
                check(f"C3 made-up seed {seed} {fig}: Mann-Whitney p", math.isclose(f["mann_whitney"]["p"], ind["p"], rel_tol=1e-9),
                      round(f["mann_whitney"]["p"], 8), round(ind["p"], 8))
    # the same file as Stata .dta gives the same result
    with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
        df = make_fake.make(4)
        df.to_csv(Path(d1, "survey.csv"), index=False)
        df.to_stata(Path(d2, "survey.dta"), write_index=False)
        r1 = ra.main([d1, "--out", str(Path(d1) / "out")])
        r2 = ra.main([d2, "--out", str(Path(d2) / "out")])
        same = json.dumps(r1["figures"], sort_keys=True, default=str) == json.dumps(r2["figures"], sort_keys=True, default=str)
        check("C3 made-up seed 4: .csv and .dta give the same figures", same, "same" if same else "differ", "same")


# ---------- C5 (added at the second check): a Stata file with value labels, and missing codes of the automation answer ----------
def c5(sf, ra, settings):
    """A real Stata file most likely carries value labels, and surveys often code "don't know" or "no answer" as 0, 9, 99 or a
    negative number. The made-up .dta of C3 has neither, so two wrong versions of the code passed every check (second check,
    29 December 2026): reading the labels in place of the codes, and an automation cut written as "at most 2"."""
    base = make_fake.make(5)
    auto_lab = {1: "strongly automated", 2: "predominantly automated", 3: "mixed", 4: "predominantly manual", 5: "completely manual"}
    band_lab = {int(k): v for k, v in settings["band_labels"].items()}
    ctry_lab = {1: "Germany", 2: "Poland", 3: "Czechia", 4: "Slovakia", 5: "Hungary"}
    with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
        base.to_csv(Path(d1, "survey.csv"), index=False)
        lab = base.copy()
        for c in ("Country", "Automation", "Share_1week_jobs", "Share_vet_jobs"):
            lab[c] = lab[c].astype("float64")
        lab.to_stata(Path(d2, "survey.dta"), write_index=False,
                     value_labels={"Country": ctry_lab, "Automation": auto_lab,
                                   "Share_1week_jobs": band_lab, "Share_vet_jobs": band_lab})
        r1 = ra.main([d1, "--out", str(Path(d1) / "out")])
        r2 = ra.main([d2, "--out", str(Path(d2) / "out")])
        same = json.dumps(r1["figures"], sort_keys=True, default=str) == json.dumps(r2["figures"], sort_keys=True, default=str)
        check("C5 made-up seed 5: .dta with value labels gives the same figures as .csv", same, "same" if same else "differ", "same")
    # automation answers coded as missing (0, -1, -9, 9, 99) are never selected
    rows = FIXTURE.strip().splitlines()
    extra = [f"{90 + i},1,{code},5,5,5,7,7,1.0,1,3" for i, code in enumerate((0, -1, -9, 9, 99))]
    extra += [f"{95 + i},2,{code},1,1,1,1,1,1.0,1,1" for i, code in enumerate((0, -1, -9, 9, 99))]
    with tempfile.TemporaryDirectory() as d:
        Path(d, "survey.csv").write_text("\n".join(rows + extra) + "\n")
        res = ra.main([d, "--out", str(Path(d) / "out")])
        for fig, exp in FIXTURE_EXPECTED.items():
            for region, e in exp.items():
                r = res["figures"][fig]["regions"][region]
                got = [r["counts"][b] for b in settings["valid_bands"]]
                check(f"C5 fixture with missing automation codes {fig} {region}: counts unchanged", got == e["counts"], got, e["counts"])


# ---------- C4: real-data gate (only with the authors' file) ----------
def c4(sf, settings, targets, real_dir):
    path = sf.find_survey(real_dir, settings)
    df = sf.read_survey(path)
    cnt = sf.respondents(df, settings)
    g = targets["real_data_gate"]
    want_de = g["respondents"]["Germany"][settings["n_germany_source"]]
    check("C4 real: German respondents", cnt["respondents"].get("Germany") == want_de, cnt["respondents"].get("Germany"), want_de)
    check("C4 real: CEE respondents", cnt["respondents"].get("CEE") == g["respondents"]["CEE"], cnt["respondents"].get("CEE"), g["respondents"]["CEE"])
    for region in ("Germany", "CEE"):
        check(f"C4 real: selected plants {region}", cnt["selected"].get(region) == g["selected"][region], cnt["selected"].get(region), g["selected"][region])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", default=str(HERE.parent / "code"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--real", default=None)
    a = ap.parse_args(argv)
    RESULTS.clear()
    sf, ra = load_code(a.code)
    settings = sf.load_settings(Path(a.code) / "settings.json")
    targets = json.loads((HERE / "targets.json").read_text())
    for step in (lambda: c1(sf, settings, targets), lambda: c2(sf, ra, settings), lambda: c3(sf, ra, settings),
                 lambda: c5(sf, ra, settings)):
        try:
            step()
        except (Exception, SystemExit) as e:  # a crash is a failed check
            check(f"crash: {type(e).__name__}: {str(e)[:120]}", False, "crash", "no crash")
    if a.real:
        c4(sf, settings, targets, a.real)
    lines = [f"{'PASS' if ok else 'FAIL'}\t{name}\tours={ours}\ttarget={target}" for name, ok, ours, target in RESULTS]
    nfail = sum(1 for r in RESULTS if not r[1])
    lines.append(f"{len(RESULTS) - nfail} passed, {nfail} failed")
    if a.out:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        (Path(a.out) / "checks.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[-1:]) if not a.out else f"checks written; {lines[-1]}")
    for ln in lines:
        if ln.startswith("FAIL"):
            print(ln)
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
