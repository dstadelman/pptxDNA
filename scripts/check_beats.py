"""Validate beat files, including that quotes are really on the slide. usage: check_beats.py BEATS_DIR FILE GROUP_FILE"""
import json, re, sys
from pathlib import Path
B = Path(sys.argv[1]); full = json.loads((B / "fulltext.json").read_text(encoding="utf-8")); n = lambda t: re.sub(r"[\W_]+", "", t.lower())
want = re.findall(r"===== (D\d\d)", Path(sys.argv[3]).read_text(encoding="utf-8")); beats = "change stakes_bad stakes_good promised_land gifts evidence_case evidence_data".split(); got, bad = set(), []
for i, l in enumerate(Path(sys.argv[2]).read_text(encoding="utf-8-sig").splitlines(), 1):
    if not l.strip(): continue
    d, b, v, s, q = (l.split("\t") + [""] * 5)[:5]; got.add((d, b))
    if b not in beats or v not in ("clear", "partial", "absent"): bad.append(f"line {i}: bad beat or verdict"); continue
    if v != "absent":
        if f"{d}/{s.strip()}" not in full: bad.append(f"line {i}: no slide {s} in {d}")
        elif len(q.split()) < 3 or n(q) not in n(full[f"{d}/{s.strip()}"]): bad.append(f"line {i}: quote not found on {d} slide {s}")
miss = [f"{d} {b}" for d in want for b in beats if (d, b) not in got]
if miss: bad.append(f"missing: {miss}")
print("\n".join(bad) or f"OK {len(want)} decks"); sys.exit(bool(bad))
