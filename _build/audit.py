"""Audit index.html: heading outline order, required meta tags, JSON-LD validity."""
import json, re, sys
from html.parser import HTMLParser

s = open(sys.argv[1]).read()

class H(HTMLParser):
    def __init__(self):
        super().__init__(); self.heads = []; self.cur = None; self.buf = ""; self.metas = []; self.links = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if re.fullmatch(r"h[1-6]", tag): self.cur = int(tag[1]); self.buf = ""
        if tag == "meta": self.metas.append(a)
        if tag == "link": self.links.append(a)
    def handle_endtag(self, tag):
        if self.cur and tag == f"h{self.cur}":
            self.heads.append((self.cur, " ".join(self.buf.split()))); self.cur = None
    def handle_data(self, d):
        if self.cur: self.buf += d

p = H(); p.feed(s)
errors = []
prev = 0
for lvl, txt in p.heads:
    if prev == 0 and lvl != 1: errors.append(f"첫 제목이 H1이 아님: H{lvl} {txt}")
    if prev and lvl > prev + 1: errors.append(f"단계 건너뜀: H{prev} → H{lvl} '{txt}'")
    prev = lvl
if sum(1 for l, _ in p.heads if l == 1) != 1: errors.append("H1이 정확히 1개가 아님")

names = {m.get("name") or m.get("property") or m.get("http-equiv") for m in p.metas}
need = ["description", "keywords", "author", "robots", "googlebot", "Yeti", "viewport",
        "og:type", "og:site_name", "og:locale", "og:title", "og:description", "og:url", "og:image",
        "og:image:width", "og:image:height", "og:image:alt",
        "twitter:card", "twitter:title", "twitter:description", "twitter:image",
        "geo.region", "geo.position", "theme-color", "format-detection"]
for n in need:
    if n not in names: errors.append(f"메타 없음: {n}")
rels = {(l.get("rel"), l.get("hreflang")) for l in p.links}
for r in [("canonical", None), ("alternate", "ko-KR"), ("alternate", "x-default"), ("icon", None), ("apple-touch-icon", None), ("manifest", None)]:
    if r not in rels: errors.append(f"링크 없음: {r}")
title = re.search(r"<title>(.*?)</title>", s).group(1)
desc = next(m["content"] for m in p.metas if m.get("name") == "description")

blocks = re.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>', s)
for b in blocks: json.loads(b)

print("== 제목 구조 ==")
for lvl, txt in p.heads: print("  " * (lvl - 1) + f"H{lvl} {txt}")
print(f"\n제목 {len(p.heads)}개 · 메타 {len(p.metas)}개 · title {len(title)}자 · description {len(desc)}자 · JSON-LD 블록 {len(blocks)}개 정상")
print("문제:", errors or "없음")
sys.exit(1 if errors else 0)
