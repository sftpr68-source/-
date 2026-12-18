"""Price lists transcribed by hand from the image price sheets on barogclinic.com/gangnam/treatment/
and the December 2026 event pop-ups (checked against the images one by one on 2026-12-18).

prices_treatment.txt  "## 분류|프로그램" then  시술|설명|정상가|할인가|할인율
prices_december.txt   "## 이벤트 이름"    then  시술|설명|이벤트가|할인율
"""
import os
HERE = os.path.dirname(__file__)

def _num(s):
    return int(s) if s.strip() else None

def _load(name, cols):
    groups, cur = [], None
    for line in open(os.path.join(HERE, name), encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip():
            continue
        if line.startswith("## "):
            cur = {"title": line[3:].strip(), "items": []}
            groups.append(cur)
            continue
        parts = line.split("|")
        assert len(parts) == cols, (name, line)
        cur["items"].append(parts)
    return groups

PRICE_GROUPS = []  # [{"cat", "prog", "items":[{"name","note","regular","price","pct"}]}]
for g in _load("prices_treatment.txt", 5):
    cat, prog = g["title"].split("|")
    PRICE_GROUPS.append({"cat": cat, "prog": prog, "items": [
        {"name": n, "note": d, "regular": _num(r), "price": _num(p), "pct": _num(c)} for n, d, r, p, c in g["items"]]})

DEC_PERIOD = ("2026-12-01", "2026-12-31")
DEC_EVENTS = [{"title": g["title"], "items": [
    {"name": n, "note": d, "price": _num(p), "pct": _num(c)} for n, d, p, c in g["items"]]} for g in _load("prices_december.txt", 4)]

EVENT_CAT = "이벤트"
PRICE_CATS = []  # categories of the regular price list, in page order
for g in PRICE_GROUPS:
    if g["cat"] != EVENT_CAT and g["cat"] not in PRICE_CATS:
        PRICE_CATS.append(g["cat"])

def won(n):
    return f"{n:,}원"
