"""Agreement between first-pass and second-pass tags. usage: score_tags.py LABEL_DIR"""
import collections, sys
from pathlib import Path
def load(pat):
    r = {}
    for f in sorted(Path(sys.argv[1]).glob(pat)):
        for l in f.read_text(encoding="utf-8-sig").splitlines():
            if l.strip(): c = l.split("\t") + [""]; r[int(c[0])] = c[1:5]
    return r
def kappa(p):
    n = len(p); o = sum(a == b for a, b in p) / n; A, B = (collections.Counter(x[i] for x in p) for i in (0, 1))
    e = sum(A[k] * B[k] for k in A) / n / n; return o, (o - e) / (1 - e) if e < 1 else 1
a, b = load("batch_*.tsv"), load("second_[0-9]*.tsv"); ids = sorted(a.keys() & b.keys())
print(f"first pass {len(a)}, second pass {len(b)}, both {len(ids)}")
for i, nm in ((0, "layout"), (1, "job")):
    p = [(a[k][i], b[k][i]) for k in ids]; o, kp = kappa(p); print(f"\n{nm}: agree {o:.0%}, kappa {kp:.2f}")
    hi = [(a[k][i], b[k][i]) for k in ids if a[k][2] == b[k][2] == "high"]
    if hi: print(f"  both confident: {sum(x == y for x, y in hi)}/{len(hi)}")
    for pr, c in collections.Counter(tuple(sorted(x)) for x in p if x[0] != x[1]).most_common(12): print("  ", c, " / ".join(pr))
    t = collections.defaultdict(lambda: [0, 0])
    for x, y in p:
        for q in {x, y}: t[q][1] += 1; t[q][0] += x == y
    print("   per tag (agreed/used by either):", ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in sorted(t.items(), key=lambda z: -z[1][1])))
