"""Join tags to measurements and look for repeating structure. usage: shotlist.py OUT_DIR"""
import collections, itertools, json, sys
from pathlib import Path
import numpy as np
O = Path(sys.argv[1]); S = json.loads((O / "slides.json").read_text(encoding="utf-8")); T = {}
for f in (O / "labels").glob("batch_*.tsv"):
    for l in f.read_text(encoding="utf-8-sig").splitlines():
        if l.strip(): c = l.split("\t") + [""]; T[int(c[0])] = c[1:5]
assert len(T) == len(S)
for i, s in enumerate(S, 1): s["layout"], s["job"], s["conf"], s["note"] = T[i]; s["job"] = {"options": "propose", "recommend": "propose"}.get(s["job"], s["job"])
(O / "tagged.json").write_text(json.dumps(S, ensure_ascii=False, indent=0), encoding="utf-8")
D = {k: list(g) for k, g in itertools.groupby(S, key=lambda s: s["deck"])}
(O / "shotlists.txt").write_text("\n\n".join(k + "\n" + "\n".join(f"{s['slide']:4} {s['layout']:18}{s['job']:11}{s['words']:4}w  {s['title'][:110]}" for s in g) for k, g in D.items()), encoding="utf-8")
D = {k: g for k, g in D.items() if len(g) >= 8}
READ = ("transportation-and-ware", "here", "capturing-the-full", "helping-global", "emerging-generative", "covid-19", "download-the-presentation")
R = [k for k in D if any(k.replace("mckinsey-", "").startswith(r) for r in READ)]; K = [k for k in D if k not in R]
sh = lambda ks, f, v: 100 * np.mean([np.mean([s[f] == v for s in D[k]]) for k in ks])
for f in ("layout", "job"):
    print(f"\n{f}: average share per deck %, all / read / talk, decks using it")
    for v, _ in sorted(((v, sh(D, f, v)) for v in {s[f] for s in S}), key=lambda x: -x[1]): print(f"  {v:18}{sh(D,f,v):5.1f}{sh(R,f,v):6.1f}{sh(K,f,v):6.1f}   {sum(any(s[f]==v for s in g) for g in D.values())}/{len(D)}")
CH = {"waterfall", "stacked_columns", "clustered_columns", "benchmark_bars", "mekko", "line", "other_chart", "map"}
print("any chart: all/read/talk", *[round(100*np.mean([np.mean([s['layout'] in CH for s in D[k]]) for k in ks])) for ks in (D, R, K)])
print("\njob mix by fifth of deck, % (deck-averaged)"); J = ["open", "navigate", "summarize", "context", "problem", "analysis", "propose", "plan", "example", "reference"]
print(" " * 11 + "".join(f"{j[:9]:>10}" for j in J))
for q in range(5): print(f"  fifth {q+1}  " + "".join(f"{100*np.mean([np.mean([s['job']==j for s in g if min(4,int(5*(s['slide']-1)/len(g)))==q]) for g in D.values()]):10.0f}" for j in J))
print("\njob -> look: words and colour relative to own deck's median, chart %, top layouts")
for j in J:
    r = [(s["words"] / np.median([x["words"] for x in g]), s) for g in D.values() for s in g if s["job"] == j]; c = collections.Counter(s["layout"] for _, s in r)
    print(f"  {j:10} n={len(r):3} decks={len({s['deck'] for _,s in r}):2} words x{np.median([a for a,_ in r]):.2f} chart {100*np.mean([s['layout'] in CH for _,s in r]):3.0f}%  {', '.join(f'{a} {b}' for a,b in c.most_common(4))}")
rng = np.random.default_rng(0)
def grams(DD, f, n): return collections.Counter(x for k, seq in DD.items() for x in set(zip(*[seq[i:] for i in range(n)])))
def collapse(q): return [a for a, _ in itertools.groupby(q)]
for f, n in (("job", 2), ("job", 3), ("layout", 2), ("layout", 3)):
    Q = {k: [s[f] for s in g[1:]] for k, g in D.items()}; o = grams({k: collapse(v) for k, v in Q.items()}, f, n); acc = collections.Counter(); mx = []
    for _ in range(300):
        z = grams({k: collapse(list(rng.permutation(v))) for k, v in Q.items()}, f, n); acc.update(z); mx.append(max(z.values()))
    print(f"\n{f} runs of {n} (repeats collapsed): decks containing it, vs shuffled"); [print(f"  {c:2} vs {acc[g]/300:4.1f}  {' > '.join(g)}") for g, c in o.most_common(8)]
same = lambda q: np.mean([a == b for a, b in zip(q, q[1:])])
for f in ("layout", "job"):
    Q = [[s[f] for s in g[1:]] for g in D.values()]; b = [np.mean([same(rng.permutation(q)) for q in Q]) for _ in range(300)]
    print(f"next slide has same {f}: {np.mean([same(q) for q in Q]):.0%} vs shuffled {np.mean(b):.0%} (max {max(b):.0%})")
print("\nslide 2 jobs", collections.Counter(g[1]["job"] for g in D.values()), "\nlast slide jobs", collections.Counter(g[-1]["job"] for g in D.values()))
print("slides with exec_summary in first 5:", sum(any(s["layout"] == "exec_summary" for s in g[:5]) for g in D.values()), "read", sum(any(s["layout"] == "exec_summary" for s in D[k][:5]) for k in R), "/", len(R))
for k in D:
    if "usps-env" in k or "here-4" in k: print("\n", k, "\n ", " > ".join(collapse([s["job"] for s in D[k]])), "\n ", " > ".join(s["layout"] for s in D[k]))
