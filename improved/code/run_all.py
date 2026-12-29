"""Figures 1 and 2 of Krzywdzinski (2017) from a plant-level survey file.

Usage: python3 code/run_all.py <inputs folder> [--out <folder>] [--settings <settings.json>]

The author's survey file is unpublished: this code has never been run on it. It was tested on made-up files.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import survey_fig as sf  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--out", default=None)
    ap.add_argument("--settings", default=None)
    a = ap.parse_args(argv)
    settings = sf.load_settings(a.settings)
    out = Path(a.out) if a.out else Path(__file__).resolve().parent.parent / "out"
    out.mkdir(parents=True, exist_ok=True)

    path = sf.find_survey(a.inputs, settings)
    df = sf.read_survey(path)
    sel = sf.select_automated(df, settings)
    result = {"file": path.name, "plants_in_file": int(len(df)),
              "counts": {k: {kk: int(vv) for kk, vv in v.items()} for k, v in sf.respondents(df, settings).items()},
              "settings": settings, "figures": {}}
    for fig, var in settings["outcomes"].items():
        f = sf.figure(sel, var, settings)
        result["figures"][fig] = f
        rows = ["region\tn\tband\tlabel\tcount\tshare_pct"]
        for region, r in f["regions"].items():
            for b in settings["valid_bands"]:
                rows.append(f"{region}\t{r['n']}\t{b}\t{settings['band_labels'][str(b)]}\t{r['counts'][b]}\t{r['shares'][b]:.1f}")
        (out / f"{fig}_distribution.tsv").write_text("\n".join(rows) + "\n")
        mw = f["mann_whitney"]
        print(f"{fig} ({var}): Germany n={f['regions']['Germany']['n']} median {f['regions']['Germany']['median_label']}; "
              f"CEE n={f['regions']['CEE']['n']} median {f['regions']['CEE']['median_label']}; "
              f"Mann-Whitney ({settings['mw_test']}) p = {mw['p']:.4f}")
    (out / "results.json").write_text(json.dumps(result, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    raw = json.loads((Path(a.settings) if a.settings else Path(__file__).with_name("settings.json")).read_text())
    rows = ["choice\tvalue\tplace in the paper"]
    for k, v in raw.items():
        rows.append(f"{k}\t{json.dumps(v['value'])}\t{v['place']}")
    (out / "choices.tsv").write_text("\n".join(rows) + "\n")
    return result


if __name__ == "__main__":
    main()
