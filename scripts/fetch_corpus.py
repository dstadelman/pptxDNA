"""Download every directly linked PDF on a page into a folder, with a manifest.

usage: fetch_corpus.py PAGE_HTML OUT_DIR
"""
import hashlib, html, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote

SKIP = ("scribd.com", "slideshare.net", "slideworks", "twitter.com", "instagram.com",
        "linkedin.com", "alexanderjarvis.com/mckinsey", "imgix.net")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"

class Links(HTMLParser):
    def __init__(s):
        super().__init__(); s.sec = ""; s.h = None; s.a = None; s.out = []
    def handle_starttag(s, t, attrs):
        if t in ("h2", "h3"): s.h = ""
        if t == "a": s.a = [dict(attrs).get("href") or "", ""]
    def handle_data(s, d):
        if s.h is not None: s.h += d
        if s.a: s.a[1] += d
    def handle_endtag(s, t):
        if t in ("h2", "h3") and s.h is not None: s.sec = s.h.strip(); s.h = None
        if t == "a" and s.a: s.out.append((s.sec, s.a[1].strip(), s.a[0].strip())); s.a = None

def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:70]

def fetch(job):
    sec, title, url, dest = job
    r = {"section": sec, "title": title, "url": url}
    if not dest.exists():
        tmp = dest.with_suffix(".part")
        p = subprocess.run(["curl", "-sSL", "--max-time", "150", "--max-filesize", "150000000",
                            "-A", UA, "-w", "%{http_code}", "-o", str(tmp), url],
                           capture_output=True, text=True)
        ok = tmp.exists() and b"%PDF-" in tmp.open("rb").read(1024)
        if p.returncode or not ok:
            tmp.unlink(missing_ok=True)
            return r | {"ok": False, "error": f"http {p.stdout} {p.stderr.strip()}".strip()}
        tmp.replace(dest)
    b = dest.read_bytes()
    return r | {"ok": True, "file": dest.name, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}

page, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
p = Links(); p.feed(page.read_text(encoding="utf-8", errors="replace"))
jobs, seen, names, skipped = [], set(), set(), 0
for sec, title, url in p.out:
    if not url.startswith("http") or url in seen: continue
    seen.add(url)
    if any(x in url for x in SKIP) and not url.lower().endswith(".pdf"): skipped += 1; continue
    base = slug(title) or slug(unquote(urlparse(url).path.split("/")[-1])); n, i = base, 2
    while n in names: n = f"{base}-{i}"; i += 1
    names.add(n); jobs.append((sec, title, url, out / f"{n}.pdf"))
with ThreadPoolExecutor(6) as ex: res = list(ex.map(fetch, jobs))
hashes = {}
for r in res:
    if r["ok"]:
        if r["sha256"] in hashes: r["duplicate_of"] = hashes[r["sha256"]]
        else: hashes[r["sha256"]] = r["file"]
(out / "manifest.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
ok = [r for r in res if r["ok"]]
print(f"tried {len(res)}, got {len(ok)}, unique {len(hashes)}, skipped {skipped}, {sum(r['bytes'] for r in ok)/1e6:.0f} MB")
for r in res:
    if not r["ok"]: print("FAIL", r["title"][:60], "|", r["error"][:90], "|", r["url"][:90])
