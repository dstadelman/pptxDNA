"""Set-level comparison of measured decks. usage: analyze_set.py OUT_DIR"""
import collections, itertools, json, re, sys
from pathlib import Path
import numpy as np
S = json.loads((Path(sys.argv[1]) / "slides.json").read_text(encoding="utf-8"))
D = {k: list(g) for k, g in itertools.groupby(S, key=lambda s: s["deck"])}
D = {k: g for k, g in D.items() if len(g) >= 8}          # drop 2-slide excerpt
# hand labels, made by looking at the decks: written to be read vs. presented live
READ = ("transportation-and-ware", "here", "capturing-the-full", "helping-global", "emerging-generative", "covid-19", "download-the-presentation")
read = lambda k: any(k.replace("mckinsey-", "").startswith(r) for r in READ)
def deck(g):
    b = g[1:]; w = np.array([s["words"] for s in b]); c = [s for s in b if s["words"] > 20 and s["title"]]
    f = lambda k: float(np.median([s[k] for s in b if s[k] is not None]))
    return {"slides": len(g), "words/slide": np.median(w), "title words": np.median([s["title_words"] for s in c]),
        "long titles (7+ words) %": 100 * np.mean([s["title_words"] >= 7 for s in c]), "title pt": f("title_pt"), "body pt": f("body_pt"),
        "title/body ratio": f("title_pt") / f("body_pt"), "fonts/slide": f("fonts"), "ink %": 100 * f("ink"), "colour %": 100 * f("colour"),
        "data slides %": 100 * np.mean([s["kind"] == "data" for s in b]), "sparse+picture %": 100 * np.mean([s["kind"] in ("sparse", "picture", "no_text") for s in b]),
        "slide-to-slide change": f("change"), "word swing (CV)": w.std() / w.mean(),
        "title y sd %": 100 * np.std([s["title_y"] for s in c])}
M = {k: deck(g) for k, g in D.items()}
R = [k for k in M if read(k)]; T = [k for k in M if not read(k)]
print(f"{len(M)} decks, {len(R)} read, {len(T)} talk\n{'metric':26}{'all med':>8}{'p25':>7}{'p75':>7}{'spread':>8}{'READ':>8}{'TALK':>8}")
for m in next(iter(M.values())):
    v = np.array([M[k][m] for k in M]); a, q, z = np.percentile(v, [25, 50, 75])
    print(f"{m:26}{q:8.2f}{a:7.2f}{z:7.2f}{(z-a)/q:8.0%}{np.median([M[k][m] for k in R]):8.2f}{np.median([M[k][m] for k in T]):8.2f}")
print("\nwords relative to own deck median, by fifth of the deck (median over decks)")
for nm, K in (("READ", R), ("TALK", T)):
    P = [[np.median([s["words"] for s in D[k][1:]][int(j*(len(D[k])-1)/5):max(int(j*(len(D[k])-1)/5)+1, int((j+1)*(len(D[k])-1)/5))]) / M[k]["words/slide"] for j in range(5)] for k in K]
    print(nm, np.round(np.median(P, 0), 2), "p25", np.round(np.percentile(P, 25, 0), 2), "p75", np.round(np.percentile(P, 75, 0), 2))
print("\nfirst slides, median words:", [int(np.median([g[i]["words"] for g in D.values()])) for i in range(8)])
print("slide 2 titles:", [g[1]["title"][:38] for g in D.values()])
rng = np.random.default_rng(0)
def same(seq): return np.mean([a == b for a, b in zip(seq, seq[1:])])
obs = np.mean([same([s["kind"] for s in g[1:]]) for g in D.values()])
sh = [np.mean([same(list(rng.permutation([s["kind"] for s in g[1:]]))) for g in D.values()]) for _ in range(300)]
print(f"\nnext slide same kind: {obs:.0%}; shuffled order: {np.mean(sh):.0%} (95% {np.percentile(sh,2.5):.0%}-{np.percentile(sh,97.5):.0%})")
u = [k for k in M if "usps-env" in k] + [k for k in M if "here-4" in k]
print("\nUSPS pair", *[f"{m}: {M[u[0]][m]:.1f} / {M[u[1]][m]:.1f}" for m in M[u[0]]], sep="\n  ")
