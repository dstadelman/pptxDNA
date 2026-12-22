"""Combine two independent beat passes. usage: tally_beats.py BEATS_DIR"""
import collections, json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); B = Path(sys.argv[1]); names = json.loads((B / "decks.json").read_text(encoding="utf-8"))
def load(p):
    r = {}
    for f in sorted(B.glob(f"pass_{p}*.tsv")):
        for l in f.read_text(encoding="utf-8-sig").splitlines():
            if l.strip(): d, b, v, s, q = (l.split("\t") + [""] * 5)[:5]; r[d, b] = ({"absent": 0, "partial": 1, "clear": 2}[v], int(s) if s.strip() else None, q)
    return r
P = load("A"), load("B"); BE = "change stakes_bad stakes_good promised_land gifts evidence_case evidence_data".split()
READ = ("transportation-and-ware", "here", "capturing-the-full", "helping-global", "emerging-generative", "covid-19", "download-the-presentation")
D = [d for d in names if all((d, b) in p for p in P for b in BE)]; talk = [d for d in D if not any(names[d].replace("mckinsey-", "").startswith(r) for r in READ)]
v = lambda p, d, b: p[d, b][0]
FIVE = {"change": lambda p, d: v(p, d, "change"), "stakes": lambda p, d: max(v(p, d, "stakes_bad"), v(p, d, "stakes_good")), "stakes_both": lambda p, d: min(v(p, d, "stakes_bad"), v(p, d, "stakes_good")),
        "promised_land": lambda p, d: v(p, d, "promised_land"), "gifts": lambda p, d: v(p, d, "gifts"), "evidence": lambda p, d: max(v(p, d, "evidence_case"), v(p, d, "evidence_data")), "evidence_case": lambda p, d: v(p, d, "evidence_case")}
CORE = ["change", "stakes", "promised_land", "gifts", "evidence"]
for nm, S in (("all", D), ("presented", talk), ("reading", [d for d in D if d not in talk])):
    print(f"\n{nm}: {len(S)} decks. both judges clear / both at least partial / A clear, B clear")
    for k, f in FIVE.items(): print(f"  {k:14}{sum(all(f(p,d)==2 for p in P) for d in S):3} /{sum(all(f(p,d)>=1 for p in P) for d in S):3} / {sum(f(P[0],d)==2 for d in S)}, {sum(f(P[1],d)==2 for d in S)}")
    for lab, t in (("clear", 2), ("at least partial", 1)):
        h = [[d for d in S if all(FIVE[b](p, d) >= t for b in CORE)] for p in P]; print(f"  all five {lab}: A {len(h[0])}, B {len(h[1])}, both {len(set(h[0]) & set(h[1]))}", sorted(set(h[0]) & set(h[1])))
x = [(v(P[0], d, b), v(P[1], d, b)) for d in D for b in BE]; print(f"\nexact agreement {sum(a==b for a,b in x)/len(x):.0%}; present-or-not {sum((a>0)==(b>0) for a,b in x)/len(x):.0%}; clear vs absent clashes {sum(abs(a-b)==2 for a,b in x)}/{len(x)}")
for b in BE: print(f"  {b:14} exact {sum(v(P[0],d,b)==v(P[1],d,b) for d in D)}/{len(D)}")
print("\ndeck (A/B per beat: 2 clear 1 partial 0 absent)  " + " ".join(b[:9] for b in BE))
for d in sorted(D, key=lambda d: -sum(min(2, FIVE[b](p, d)) for p in P for b in CORE)): print(f"{d}{'' if d in talk else ' R'} {sum(FIVE[b](p,d) for p in P for b in CORE)/2:4.1f} ", " ".join(f"{v(P[0],d,b)}/{v(P[1],d,b)}" for b in BE), names[d].replace("mckinsey-", "")[:55])
print("\norder: of decks where a judge found both beats, how often the first comes earlier (ties apart)")
first = lambda p, d, k: min([p[d, b][1] for b in BE if b.startswith(k) and p[d, b][1]], default=None)
for a, b in (("change", "stakes"), ("stakes", "promised"), ("promised", "gifts"), ("gifts", "evidence")):
    z = [(first(p, d, a), first(p, d, b)) for p in P for d in D]; z = [q for q in z if None not in q]; print(f"  {a} before {b}: {sum(i<j for i,j in z)}/{len(z)}, same slide {sum(i==j for i,j in z)}")
for j, p in zip("AB", P):
    ok = [d for d in D if all(first(p, d, k) for k in ("change", "stakes", "promised", "gifts", "evidence"))]; print("  full order respected", j, [d for d in ok if (lambda s: s == sorted(s))([first(p, d, k) for k in ("change", "stakes", "promised", "gifts", "evidence")])], "of", len(ok))
print("\npromised land quotes"); [print(f"  {d} {j} {p[d,'promised_land'][0]} s{p[d,'promised_land'][1]}: {p[d,'promised_land'][2][:130]}") for d in D for j, p in zip("AB", P) if p[d, "promised_land"][0]]
