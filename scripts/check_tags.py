"""Validate tag files. usage: check_tags.py FILE.tsv FIRST_ID LAST_ID
Each line: id <TAB> layout <TAB> job <TAB> confidence(high|low) <TAB> note"""
import re, sys
from pathlib import Path
doc = (Path(__file__).parent.parent / "docs/layouts.md").read_text(encoding="utf-8")
a, b = doc.split("## Job"); L, J = (set(re.findall(r"^\| `(\w+)` \|", x, re.M)) for x in (a, b))
f, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); seen, bad = set(), []
for n, line in enumerate(Path(f).read_text(encoding="utf-8-sig").splitlines(), 1):
    if not line.strip(): continue
    c = line.split("\t")
    if len(c) < 4 or not c[0].isdigit(): bad.append(f"line {n}: need id, layout, job, confidence separated by tabs"); continue
    i = int(c[0])
    if i in seen: bad.append(f"line {n}: id {i} repeated")
    seen.add(i)
    if c[1] not in L: bad.append(f"line {n}: unknown layout {c[1]!r}")
    if c[2] not in J: bad.append(f"line {n}: unknown job {c[2]!r}")
    if c[3] not in ("high", "low"): bad.append(f"line {n}: confidence must be high or low")
miss = sorted(set(range(lo, hi + 1)) - seen); extra = sorted(seen - set(range(lo, hi + 1)))
if miss: bad.append(f"missing ids: {miss}")
if extra: bad.append(f"ids outside range: {extra}")
print("\n".join(bad) if bad else f"OK {len(seen)} slides"); sys.exit(bool(bad))
