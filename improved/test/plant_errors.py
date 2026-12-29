"""Plant each error of log/frozen.txt (E1 to E8) and those added at the second check (E9, E10) in a copy of code/ and check that test_all.py fails.

Usage: python3 test/plant_errors.py [--out <folder for planted.txt>]
Exit status 1 when a planted error passes the tests or a planted edit did not apply.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parent / "code"

PLANTS = [
    ("E1 automation cut too wide (mixed kept)", "settings.json", '"value": [1, 2],', '"value": [1, 2, 3],'),
    ("E2 automation cut too narrow (strongly only)", "settings.json", '"value": [1, 2],', '"value": [1],'),
    ("E3 Hungary put in Germany", "settings.json", '"5": "CEE"}', '"5": "Germany"}'),
    ("E4 Hungary dropped", "settings.json", '"5": "CEE"}', '"5": "Other"}'),
    ("E5 median of the bands as a rounded mean", "survey_fig.py",
     "        if n % 2 == 1:\n            return float(v[n // 2])",
     "        return float(round(v.mean()))\n        if n % 2 == 1:\n            return float(v[n // 2])"),
    ("E6a blanks coded as zero", "survey_fig.py",
     'x = pd.to_numeric(sel[var], errors="coerce")', 'x = pd.to_numeric(sel[var], errors="coerce").fillna(0)'),
    ("E6b blanks coded as band 1", "survey_fig.py",
     'x = pd.to_numeric(sel[var], errors="coerce")', 'x = pd.to_numeric(sel[var], errors="coerce").fillna(1)'),
    ("E7 Mann-Whitney variance without the tie correction", "survey_fig.py",
     "- n1 * n2 * float((ties ** 3 - ties).sum()) / (12.0 * N * (N - 1))", "- 0.0"),
    ("E8 shares over all plants of the region, blanks included", "survey_fig.py",
     'res[region] = x[m].astype(int).to_numpy()', 'res[region] = x[sel["region"] == region].to_numpy()'),
    # added at the second check (29 December 2026): both passed the tests before check C5 was added
    ("E9 Stata value labels read in place of the codes", "survey_fig.py",
     "pd.read_stata(path, convert_categoricals=False)", "pd.read_stata(path, convert_categoricals=True)"),
    ("E10 automation cut written as at most 2 (missing codes 0 or below kept)", "survey_fig.py",
     'keep = auto.isin(settings["automation_codes_kept"])', 'keep = auto <= max(settings["automation_codes_kept"])'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    lines, bad = [], 0
    for name, fname, old, new in PLANTS:
        with tempfile.TemporaryDirectory() as d:
            cp = Path(d) / "code"
            shutil.copytree(CODE, cp, ignore=shutil.ignore_patterns("__pycache__"))
            src = (cp / fname).read_text()
            if src.count(old) != 1:
                lines.append(f"NOT APPLIED\t{name}")
                bad += 1
                continue
            (cp / fname).write_text(src.replace(old, new))
            r = subprocess.run([sys.executable, str(HERE / "test_all.py"), "--code", str(cp)],
                               capture_output=True, text=True)
            summary = [ln for ln in r.stdout.splitlines() if "passed," in ln]
            fails = [ln.split("\t")[1] for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
            caught = r.returncode != 0
            bad += 0 if caught else 1
            lines.append(f"{'CAUGHT' if caught else 'MISSED'}\t{name}\t{summary[-1] if summary else r.stderr[-200:]}\t"
                         f"first failing: {fails[0] if fails else 'none'}")
    lines.append(f"{len(PLANTS) - bad} of {len(PLANTS)} planted errors caught")
    text = "\n".join(lines) + "\n"
    if a.out:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        (Path(a.out) / "planted.txt").write_text(text)
    print(text)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
