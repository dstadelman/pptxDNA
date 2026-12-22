"""Measure every slide in a folder of PDF decks.

usage: measure_pdf.py FOLDER_OF_PDFS OUT_DIR
Writes slides.json (one row per slide) and sheets/<deck>.png (contact sheets).
Exact: words, fonts, positions. Inferred: title, kind, ink, colour, change.
"""
import collections, json, re, statistics as st, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pymupdf
from PIL import Image
pymupdf.TOOLS.mupdf_display_errors(False)
TW, CHUNK = 320, 12
norm = lambda t: re.sub(r"[\d\W_]+", "", t.lower())

def chunk(job):
    path, a, b = job
    doc, rows = pymupdf.open(path), []
    for i in range(a, b):
        p = doc[i]; W, H = p.rect.width, p.rect.height
        lines = []
        for bl in p.get_text("dict", flags=pymupdf.TEXT_PRESERVE_WHITESPACE)["blocks"]:
            for l in bl.get("lines", []):
                t = "".join(s["text"] for s in l["spans"]).strip()
                if not t: continue
                s = max(l["spans"], key=lambda s: len(s["text"].strip()))
                # text coordinates ignore the page's /Rotate flag, so apply it here
                x0, y0, x1, y1 = pymupdf.Rect(l["bbox"]) * p.rotation_matrix
                d = pymupdf.Point(l["dir"]) * pymupdf.Matrix(*list(p.rotation_matrix)[:4], 0, 0)
                lines.append(dict(t=t, size=round(s["size"] * 540 / H, 1), font=s["font"].split("+")[-1],
                                  x=x0 / W, y=y0 / H, y1=y1 / H, x1=x1 / W, horiz=d.x > .9))
        pix = p.get_pixmap(matrix=pymupdf.Matrix(TW / W, TW / W), alpha=False)
        im = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, 3)
        q = (im >> 4).reshape(-1, 3).astype(int); key = q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]
        k = np.bincount(key).argmax(); bg = np.array([k // 256, k // 16 % 16, k % 16]) * 16 + 8
        f = im.astype(int); ink = np.abs(f - bg).max(2) > 24
        sat = (f.max(2) - f.min(2)) > 50
        area = sum(abs(pymupdf.Rect(r["bbox"]) & p.rect) for r in p.get_image_info()) / (W * H)
        rows.append(dict(i=i, lines=lines, ink=float(ink.mean()), colour=float(sat.mean()),
                         dark_bg=bool(bg.mean() < 128), image_area=min(1, area),
                         vectors=len(p.get_cdrawings()), thumb=im.copy()))
    return path, rows

def finish(path, rows, out):
    n = len(rows); seen = collections.Counter(k for r in rows for k in {norm(l["t"]) for l in r["lines"]} if k)
    boiler = {k for k, c in seen.items() if n >= 6 and c > max(3, .4 * n)}
    res, prev = [], None
    for r in rows:
        L = [l for l in r["lines"] if norm(l["t"]) not in boiler or not norm(l["t"]) and l["y"] < .9]
        words = [w for l in L for w in l["t"].split()]
        nums = sum(bool(re.search(r"\d", w)) for w in words)
        top = [l for l in L if l["horiz"] and l["y"] < .3 and re.search(r"[^\W\d]{2}", l["t"])]
        title, tsize, ty = "", None, None
        if top:
            # topmost large line, plus the lines stacked directly under it
            big = max(l["size"] for l in top); T = sorted(top, key=lambda l: (round(l["y"], 2), l["x"]))
            j = next(k for k, l in enumerate(T) if l["size"] >= .8 * big); keep = [T[j]]; big = T[j]["size"]
            for l in T[j + 1:]:
                a = keep[-1]
                if abs(l["size"] - big) < 1 and l["y"] - a["y1"] < .025 and (abs(l["x"] - keep[0]["x"]) < .04 or abs(l["y"] - a["y"]) < .01 and l["x"] - a["x1"] < .02): keep.append(l)
            title, tsize, ty = " ".join(l["t"] for l in keep), big, keep[0]["y"]
        sizes = [l["size"] for l in L for _ in l["t"].split()]
        nw = len(words)
        kind = ("no_text" if nw == 0 else "sparse" if nw <= 20 else
                "data" if nums >= 12 and nums / nw >= .15 and r["vectors"] >= 10 else
                "picture" if r["image_area"] > .35 and nw < 80 else
                "text" if r["vectors"] < 25 else "diagram")
        g = np.asarray(Image.fromarray(r["thumb"]).convert("L").resize((64, 36)), int)
        res.append(dict(deck=path.stem, slide=r["i"] + 1, n=n, words=nw, num_words=nums, title=title,
            title_words=len(title.split()), title_pt=tsize, title_y=ty, body_pt=st.median(sizes) if sizes else None,
            min_pt=min(sizes) if sizes else None, fonts=len({l["font"].split("-")[0].split(",")[0] for l in L}),
            ink=round(r["ink"], 3), colour=round(r["colour"], 3), dark_bg=r["dark_bg"], image_area=round(r["image_area"], 2),
            vectors=r["vectors"], kind=kind, change=None if prev is None else round(float(np.abs(g - prev).mean() / 255), 3)))
        prev = g
    cols = 6; show = rows[:48]; h = max(r["thumb"].shape[0] for r in show) + 6
    sh = Image.new("RGB", (cols * (TW + 6), -(-len(show) // cols) * h), "#444")
    for j, r in enumerate(show): sh.paste(Image.fromarray(r["thumb"]), (j % cols * (TW + 6), j // cols * h))
    sh.save(out / "sheets" / f"{path.stem}.png")
    return res

if __name__ == "__main__":
    D, out = Path(sys.argv[1]), Path(sys.argv[2]); (out / "sheets").mkdir(parents=True, exist_ok=True)
    jobs = []
    m = D / "manifest.json"; known = json.loads(m.read_text(encoding="utf-8")) if m.exists() else []
    named = {r.get("file") for r in known}                       # PDFs dropped in by hand count too
    for r in known + [{"ok": True, "file": f.name} for f in sorted(D.glob("*.pdf")) if f.name not in named]:
        if not r["ok"] or "duplicate_of" in r: continue
        d = pymupdf.open(D / r["file"]); m = d[len(d) // 2].rect
        if m.width < m.height: print("skip portrait:", r["file"]); continue
        jobs += [(D / r["file"], a, min(a + CHUNK, len(d))) for a in range(0, len(d), CHUNK)]
    decks = collections.defaultdict(list)
    with ProcessPoolExecutor(8) as ex:
        for path, rows in ex.map(chunk, jobs): decks[path] += rows
    S = [s for p, rows in decks.items() for s in finish(p, rows, out)]
    (out / "slides.json").write_text(json.dumps(S, indent=0, ensure_ascii=False), encoding="utf-8")
    print(len(decks), "decks", len(S), "slides")
    med = lambda v: st.median(v) if v else float("nan")
    print("   n words  p90 ttlW ttlPt bodyPt  ink  col  chg data% sparse% deck")
    for p in decks:
        s = [x for x in S if x["deck"] == p.stem]; c = collections.Counter(x["kind"] for x in s); g = lambda k: [x[k] for x in s if x[k] is not None]
        print(f"{len(s):4} {med(g('words')):5.0f} {np.percentile(g('words'),90):4.0f} {med(g('title_words')):4.0f} {med(g('title_pt')):5.1f} {med(g('body_pt')):5.1f} {med(g('ink')):5.2f} {med(g('colour')):4.2f} {med(g('change')):4.2f} {c['data']/len(s):5.0%} {c['sparse']/len(s):5.0%}   {p.stem[9:65]}")
