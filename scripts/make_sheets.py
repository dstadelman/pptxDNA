"""Numbered contact sheets for tagging. usage: make_sheets.py CORPUS_DIR OUT_DIR
Writes OUT_DIR/tag/sheet_NN.png and sheet_NN.txt (id, deck, slide, title)."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw
pymupdf.TOOLS.mupdf_display_errors(False)
N, C, W, H = 20, 5, 400, 320

def sheet(job):
    k, rows, corpus, out = job
    im = Image.new("RGB", (C * W, -(-len(rows) // C) * H), "#333"); d = ImageDraw.Draw(im); docs = {}
    for j, (i, s) in enumerate(rows):
        doc = docs.setdefault(s["deck"], None) or docs.update({s["deck"]: pymupdf.open(corpus / f"{s['deck']}.pdf")}) or docs[s["deck"]]
        p = doc[s["slide"] - 1]; z = min((W - 6) / p.rect.width, (H - 22) / p.rect.height)
        x = p.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=False)
        X, Y = j % C * W, j // C * H
        im.paste(Image.frombytes("RGB", (x.w, x.h), x.samples), (X + 3, Y + 18))
        d.text((X + 4, Y + 3), f"{i}", fill="yellow", font_size=14)
    im.save(out / f"sheet_{k:02}.png")
    (out / f"sheet_{k:02}.txt").write_text("\n".join(f"{i}\t{s['deck'][:45]}\t{s['slide']}/{s['n']}\t{s['title'][:150]}" for i, s in rows), encoding="utf-8")

if __name__ == "__main__":
    corpus, base = Path(sys.argv[1]), Path(sys.argv[2]); out = base / "tag"; out.mkdir(exist_ok=True)
    S = list(enumerate(json.loads((base / "slides.json").read_text(encoding="utf-8")), 1))
    jobs = [(k, S[a:a + N], corpus, out) for k, a in enumerate(range(0, len(S), N), 1)]
    with ProcessPoolExecutor(8) as ex: list(ex.map(sheet, jobs))
    print(len(S), "slides", len(jobs), "sheets")
