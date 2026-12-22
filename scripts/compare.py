"""Compare your measured deck with a blueprint. usage: compare.py OUT_DIR BLUEPRINT.json [deck name]"""
import json, statistics as st, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
S = json.loads((Path(sys.argv[1]) / "slides.json").read_text(encoding="utf-8")); B = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
decks = sorted({s["deck"] for s in S}); want = sys.argv[3] if len(sys.argv) > 3 else decks[0]
if want not in decks or (len(sys.argv) < 4 and len(decks) > 1): sys.exit(f"Name one deck: {', '.join(decks)}")
G = [s for s in S if s["deck"] == want]; w = [s["words"] for s in G]; b = B["words"]
if not any(w): sys.exit("No readable text in this PDF: its words are pictures. Export it again from the original file.")
q = [s["slide"] for s in G if "?" in s["title"]]; med, top = st.median(b), max(b)
print(f"{'':28}{'yours':>8}{'theirs':>8}   ({want} vs {B['name']})")
for n, x, y in (("slides", len(w), len(b)), ("words, typical slide", st.median(w), med), ("words, heaviest slide", max(w), top), ("slides of 10 words or less", sum(v <= 10 for v in w), sum(v <= 10 for v in b)), ("question titles", len(q), len(B["questions"]))): print(f"{n:28}{x:8.0f}{y:8.0f}")
heavy = [s for s in G if s["words"] > top]
print("\nHeavier than their heaviest slide:", "none" if not heavy else ""); [print(f"  slide {s['slide']}: {s['words']} words  {s['title'][:70]}") for s in heavy]
print("Differences are things to look at, not mistakes.")
