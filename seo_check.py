#!/usr/bin/env python3
"""SEO health check for prepcenters.co.uk and blog.prepcenters.co.uk (built files).
Run after `python3 build.py`. Exit code 1 if there are errors."""
import re, sys, pathlib, json
ROOT = pathlib.Path(__file__).parent
MAIN, BLOG = "https://prepcenters.co.uk", "https://blog.prepcenters.co.uk"
errors, warns = [], []
def local(url):
    for base, folder in ((BLOG, ROOT / "blog"), (MAIN, ROOT)):
        if url.startswith(base):
            p = url[len(base):].split("#")[0].split("?")[0] or "/"
            if p.endswith("/"): p += "index.html"
            return folder / p.lstrip("/")
    return None
pages = [p for p in ROOT.rglob("index.html") if ".git" not in p.parts and "src" not in p.parts]
for f in pages:
    h = f.read_text(); rel = f.relative_to(ROOT)
    noindex = 'name="robots" content="noindex' in h
    t = re.search(r"<title>(.*?)</title>", h, re.S); d = re.search(r'name="description" content="(.*?)"', h)
    if not t: errors.append(f"{rel}: no <title>")
    elif not noindex and not (20 <= len(t.group(1)) <= 75): warns.append(f"{rel}: title length {len(t.group(1))}")
    if not d: errors.append(f"{rel}: no meta description")
    elif not noindex and not (70 <= len(d.group(1)) <= 165): warns.append(f"{rel}: description length {len(d.group(1))}")
    if 'rel="canonical"' not in h: errors.append(f"{rel}: no canonical")
    n_h1 = len(re.findall(r"<h1[ >]", h))
    if n_h1 != 1: errors.append(f"{rel}: {n_h1} h1 tags")
    og = re.search(r'property="og:image" content="([^"]+)"', h)
    if og and local(og.group(1)) and not local(og.group(1)).exists(): errors.append(f"{rel}: og:image missing {og.group(1)}")
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try: json.loads(m.group(1))
        except Exception: errors.append(f"{rel}: invalid JSON-LD")
    for href in set(re.findall(r'(?:href|src)="([^"]+)"', h)):
        if href.startswith(("mailto:", "tel:", "#", "https://wa.me", "https://fonts", "https://www.google", "https://amazioo.com", "https://www.linkedin")): continue
        if href.startswith("/"): errors.append(f"{rel}: relative link {href} (use absolute on blog)") if rel.parts[0] == "blog" else None; target = local(MAIN + href)
        else: target = local(href)
        if target is not None and not target.exists(): errors.append(f"{rel}: broken link {href}")
for sm, folder in ((ROOT / "sitemap.xml", ROOT), (ROOT / "blog" / "sitemap.xml", ROOT / "blog")):
    if not sm.exists(): errors.append(f"missing {sm.relative_to(ROOT)}"); continue
    for u in re.findall(r"<loc>(.*?)</loc>", sm.read_text()):
        if not local(u) or not local(u).exists(): errors.append(f"{sm.relative_to(ROOT)}: URL has no page {u}")
for v in ("googlea2139d74bd8ea1f8.html", "blog/googlea2139d74bd8ea1f8.html"):
    if not (ROOT / v).exists(): errors.append(f"verification file missing: {v}")
print(f"Checked {len(pages)} pages: {len(errors)} errors, {len(warns)} warnings")
for e in errors: print("ERROR", e)
for w in warns: print("warn ", w)
sys.exit(1 if errors else 0)
