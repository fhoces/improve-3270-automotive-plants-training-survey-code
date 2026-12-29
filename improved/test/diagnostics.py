"""Diagnostics after the result (frozen note, C1): other test and median variants on the answers rebuilt from the printed bars."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
sys.path.insert(0, str(HERE))
import survey_fig as sf  # noqa: E402
from test_all import rebuild_counts  # noqa: E402

t = json.loads((HERE / "targets.json").read_text())
lines = ["figure\tvariant\tp_or_median\tprinted"]
for fig in ("figure1", "figure2"):
    g = np.repeat(np.arange(1, 6), rebuild_counts(t[fig]["shares"]["Germany"]))
    c = np.repeat(np.arange(1, 6), rebuild_counts(t[fig]["shares"]["CEE"]))
    for v in ("normal_ties", "normal_ties_continuity", "exact"):
        lines.append(f"{fig}\tMann-Whitney {v}\t{sf.mann_whitney(g, c, v)['p']:.6f}\t{t[fig]['p']}")
    nt = sf.mann_whitney(g, c, "normal_ties")
    T, E = nt["T"], nt["E"]
    n1, n2 = len(g), len(c)
    var0 = n1 * n2 * (n1 + n2 + 1) / 12.0
    import math
    lines.append(f"{fig}\tMann-Whitney normal, no tie correction\t{math.erfc(abs(T - E) / math.sqrt(var0) / math.sqrt(2)):.6f}\t{t[fig]['p']}")
    for rule in ("stata_p50", "lower", "upper"):
        lines.append(f"{fig}\tmedian {rule} Germany / CEE\t{sf.median_band(g, rule)} / {sf.median_band(c, rule)}\t"
                     f"{t[fig]['median_band']['Germany']} / {t[fig]['median_band']['CEE']}")
out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "out"
(out / "diagnostics.tsv").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
