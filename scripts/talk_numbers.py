"""Construction numbers for presented decks only. usage: talk_numbers.py OUT_DIR"""
import itertools, json, sys
from pathlib import Path
import numpy as np
S = json.loads((Path(sys.argv[1]) / "tagged.json").read_text(encoding="utf-8"))
READ = ("transportation-and-ware", "here", "capturing-the-full", "helping-global", "emerging-generative", "covid-19", "download-the-presentation")
D = {k: list(g) for k, g in itertools.groupby(S, key=lambda s: s["deck"])}
D = {k: g for k, g in D.items() if len(g) >= 8 and not any(k.replace("mckinsey-", "").startswith(r) for r in READ)}
run = lambda q: max(len(list(g)) for _, g in itertools.groupby(q))
def m(g):
    b = [s for s in g if s["job"] not in ("open", "navigate", "reference")]; w = np.array([s["words"] for s in b])
    first = lambda js: next((100 * (s["slide"] - 1) / len(g) for s in g if s["job"] in js), np.nan)
    dense = [s["words"] > 1.25 * np.median(w) for s in b]
    return {"slides": len(g), "words, typical slide": np.median(w), "words, heaviest slide": w.max(), "body pt": np.median([s["body_pt"] for s in b if s["body_pt"]]),
      "title words": np.median([s["title_words"] for s in b if s["title"]]), "distinct layouts per 10 slides": np.mean([len({s["layout"] for s in b[i:i+10]}) for i in range(max(1, len(b)-9))]) if len(b) >= 10 else np.nan,
      "longest same-layout run": run([s["layout"] for s in b]), "longest same-job run": run([s["job"] for s in b]),
      "longest run of heavy slides": max([len(list(x)) for v, x in itertools.groupby(dense) if v], default=0),
      "light slides (<=20 words) %": 100 * np.mean([s["words"] <= 20 for s in g]), "first problem at % of deck": first({"problem"}), "first proposal at % of deck": first({"propose"})}
M = [m(g) for g in D.values()]; print(len(M), "presented decks"); u = next(m(g) for k, g in D.items() if "usps-env" in k)
print(f"{'':34}{'p25':>7}{'median':>8}{'p75':>7}{'decks':>7}{'USPS':>7}")
for k in M[0]:
    v = np.array([x[k] for x in M], float); v = v[~np.isnan(v)]; print(f"{k:34}{np.percentile(v,25):7.1f}{np.median(v):8.1f}{np.percentile(v,75):7.1f}{len(v):7}{u[k]:7.1f}")
