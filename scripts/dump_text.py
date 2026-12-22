"""Slide text for beat judging, in balanced groups. usage: dump_text.py CORPUS_DIR OUT_DIR GROUPS"""
import collections, itertools, json, sys
from pathlib import Path
import pymupdf
pymupdf.TOOLS.mupdf_display_errors(False)
C, O, n = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
S = json.loads((O / "tagged.json").read_text(encoding="utf-8"))
for i, s in enumerate(S, 1): s["id"] = i
D = [list(g) for _, g in itertools.groupby(S, key=lambda s: s["deck"])]; D = [g for g in D if len(g) >= 8]
cap = lambda g: 45 if len(g) > 100 else 110
G = [[0, []] for _ in range(n)]
for k, g in sorted(enumerate(D, 1), key=lambda x: -sum(min(s["words"], cap(x[1])) for s in x[1])):
    b = min(G, key=lambda x: x[0]); b[0] += sum(min(s["words"], cap(g)) for s in g); b[1].append((k, g))
full = {}
for j, (_, ds) in enumerate(G, 1):
    out = []
    for k, g in sorted(ds):
        d = pymupdf.open(C / f"{g[0]['deck']}.pdf"); out.append(f"\n===== D{k:02} {g[0]['deck']} ({len(g)} slides, sheet ids {g[0]['id']}-{g[-1]['id']}) =====")
        for s in g:
            t = " ".join(d[s["slide"] - 1].get_text().split()); full[f"D{k:02}/{s['slide']}"] = t; w = t.split()
            out.append(f"[{s['slide']}] TITLE: {s['title']} || {' '.join(w[:cap(g)])}{' …' if len(w) > cap(g) else ''}")
    f = O / "beats" / f"group_{j}.txt"; f.write_text("\n".join(out), encoding="utf-8"); print(f.name, [f"D{k:02}" for k, _ in sorted(ds)], f.stat().st_size // 1000, "KB", len(out), "lines")
(O / "beats" / "fulltext.json").write_text(json.dumps(full, ensure_ascii=False), encoding="utf-8")
(O / "beats" / "decks.json").write_text(json.dumps({f"D{k:02}": g[0]["deck"] for k, g in enumerate(D, 1)}), encoding="utf-8")
