"""Build the 바로그의원 강남점 AEO/GEO homepage from data.py + the design system tokens."""
import json, os, shutil, sys
from html import escape as e
sys.path.insert(0, os.path.dirname(__file__))
from data import *  # noqa
from prices import PRICE_GROUPS, DEC_EVENTS, DEC_PERIOD, EVENT_CAT, won  # noqa

OUT = sys.argv[1]
DS = sys.argv[2]  # design system project folder (tokens.json, fonts/)
C = CLINIC

# ---------- tokens.css from the design system ----------
t = json.load(open(os.path.join(DS, "tokens.json")))
css = ["/* 바로그의원 — generated from the design system tokens.json */", ":root {"]
for tok in t["color"]["tokens"]:
    css.append(f"  --{tok['name']}: {tok['value']};")
for fam in ("spacing", "radius", "shadow", "size"):
    for tok in t[fam]["tokens"]:
        css.append(f"  --{tok['name']}: {tok['value']};")
css.append(f"  --font-sans: {t['type']['families']['sans']};")
css.append("}")
for f in t["type"]["fonts"]:
    css.append(f"@font-face {{ font-family: '{f['family']}'; font-weight: {f['weight']}; font-style: normal; font-display: swap; src: url('../{f['file']}') format('woff2'); }}")
os.makedirs(f"{OUT}/assets/css", exist_ok=True)
os.makedirs(f"{OUT}/assets/fonts", exist_ok=True)
open(f"{OUT}/assets/css/tokens.css", "w").write("\n".join(css).replace("url('../fonts/", "url('../fonts/") + "\n")
for f in t["type"]["fonts"]:
    shutil.copy(os.path.join(DS, f["file"]), f"{OUT}/assets/fonts/")

# ---------- JSON-LD ----------
ORG_ID, SITE_ID, CLINIC_ID, PAGE_ID = SITE + "/#organization", SITE + "/#website", PAGE + "#clinic", PAGE + "#webpage"
same_as = sorted({l["href"] for c in CONTACTS for l in c["links"] if l["href"].startswith("http") and "booking.naver" not in l["href"] and "barogclinic.com" not in l["href"]} | {C["map_naver"], C["map_google"]})
all_treatments = list(dict.fromkeys([x for k, v in TREATMENTS.items() if k != "이벤트 프로그램" for x in v] + ["써마지", "온다리프팅", "티타늄 리프팅", "웰빙주사"]))
def _offer(name, price, regular=None, valid=None):
    o = {"@type": "Offer", "name": name, "price": price, "priceCurrency": "KRW", "itemOffered": {"@type": "MedicalProcedure", "name": name}}
    if regular:
        o["priceSpecification"] = [{"@type": "UnitPriceSpecification", "price": regular, "priceCurrency": "KRW", "priceType": "https://schema.org/ListPrice"}, {"@type": "UnitPriceSpecification", "price": price, "priceCurrency": "KRW"}]
    if valid:
        o["validFrom"], o["validThrough"] = valid
        o["priceSpecification"] = {"@type": "UnitPriceSpecification", "price": price, "priceCurrency": "KRW", "valueAddedTaxIncluded": False}
    return o
def _iname(g, i):
    n = i["name"] if g["prog"] in i["name"] or g["cat"] == EVENT_CAT else f"{g['prog']} {i['name']}"
    return n + (f" ({i['note']})" if i["note"] else "")
offer_catalog = {"@type": "OfferCatalog", "name": f"{C['name']} 시술 가격", "itemListElement": [
    {"@type": "OfferCatalog", "name": f"{g['cat']} · {g['prog']}", "itemListElement": [_offer(_iname(g, i), i["price"], i["regular"]) for i in g["items"]]} for g in PRICE_GROUPS] + [
    {"@type": "OfferCatalog", "name": f"12월 {ev['title']}" if not ev["title"].startswith("12월") else ev["title"], "itemListElement": [_offer((ev["title"].split(" · ")[1] + " " if " · " in ev["title"] else "") + i["name"] + (f" ({i['note']})" if i["note"] else ""), i["price"], valid=DEC_PERIOD) for i in ev["items"]]} for ev in DEC_EVENTS]}
graph = [
    {"@type": "Organization", "@id": ORG_ID, "name": C["brand"], "alternateName": C["brand_en"], "url": SITE + "/",
     "logo": {"@type": "ImageObject", "url": C["logo"]},
     "subOrganization": [{"@type": "MedicalClinic", "name": f"{C['brand']} {b}", "url": SITE + u} for b, u in BRANCHES if u != "/gangnam/"]},
    {"@type": "WebSite", "@id": SITE_ID, "url": SITE + "/", "name": C["brand"], "inLanguage": "ko-KR", "publisher": {"@id": ORG_ID}},
    {"@type": ["MedicalClinic", "MedicalBusiness"], "@id": CLINIC_ID, "name": C["name"], "alternateName": C["name_en"],
     "url": PAGE, "image": C["og_image"], "logo": C["logo"], "telephone": C["phone_e164"],
     "description": f"{C['name']}은 {C['address_ko']}({C['near']})에 있는 의원으로, 보톡스·필러·리프팅·피부·제모·비만·안티에이징 시술을 안내합니다.",
     "address": {"@type": "PostalAddress", "streetAddress": C["street"], "addressLocality": C["locality"], "addressRegion": C["region"], "addressCountry": "KR"},
     "geo": {"@type": "GeoCoordinates", "latitude": C["lat"], "longitude": C["lng"]},
     "hasMap": C["map_google"],
     "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": [f"https://schema.org/{d}" for d in h["days"]], "opens": h["open"], "closes": h["close"]} for h in HOURS],
     "availableLanguage": ["ko", "zh-Hant", "zh-Hans", "ja", "en", "th", "vi"],
     "availableService": [{"@type": "MedicalProcedure", "name": n} for n in all_treatments],
     "hasOfferCatalog": offer_catalog,
     "knowsAbout": CATEGORIES,
     "parentOrganization": {"@id": ORG_ID},
     "employee": [{"@type": "Person", "name": d["name"], "jobTitle": d["title"], "honorificPrefix": "Dr.", **({"image": d["photo"]} if d["photo"] else {}), "description": " / ".join(d["career"])} for d in DOCTORS],
     "taxID": C["biz_no"],
     "sameAs": same_as,
     "potentialAction": {"@type": "ReserveAction", "target": {"@type": "EntryPoint", "urlTemplate": C["booking"], "inLanguage": "ko", "actionPlatform": ["https://schema.org/DesktopWebPlatform", "https://schema.org/MobileWebPlatform"]}, "name": "네이버 예약"},
     "contactPoint": [{"@type": "ContactPoint", "telephone": C["phone_e164"], "contactType": "reservations", "areaServed": "KR", "availableLanguage": ["ko"]}]},
    {"@type": "WebPage", "@id": PAGE_ID, "url": PAGE, "name": f"{C['name']} — 위치·진료시간·의료진·예약", "inLanguage": "ko-KR",
     "isPartOf": {"@id": SITE_ID}, "about": {"@id": CLINIC_ID}, "dateModified": UPDATED,
     "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
         {"@type": "ListItem", "position": 1, "name": C["brand"], "item": SITE + "/"},
         {"@type": "ListItem", "position": 2, "name": "강남점", "item": PAGE}]},
     "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["#summary", "#faq"]}},
    {"@type": "FAQPage", "@id": PAGE + "#faq", "inLanguage": "ko-KR", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]
jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

# ---------- HTML ----------
def contact_row(c):
    links = "".join(f'<a class="bg-contact__sns" href="{e(l["href"])}" aria-label="{e(c["name"])} {e(l["label"])}" rel="noopener"><img src="{e(l["icon"])}" alt="" width="28" height="28" loading="lazy"></a>' for l in c["links"])
    return (f'<li class="bg-contact" lang="{c["lang"]}"><div class="bg-contact__language"><span class="bg-contact__flag"><img src="{e(c["flag"])}" alt="" width="34" height="34" loading="lazy"></span>'
            f'<strong class="bg-contact__name">{e(c["name"])}</strong></div><div class="bg-contact__links">{links}</div></li>')

def doctor(d):
    photo = f'<img src="{e(d["photo"])}" alt="{e(d["name"])} {e(d["title"])}" width="80" height="80" loading="lazy">' if d["photo"] else ""
    career = "".join(f"<li>{e(x)}</li>" for x in d["career"])
    return (f'<li class="bg-doctor"><div class="bg-doctor__photo">{photo}</div><div class="bg-doctor__body">'
            f'<h3 class="bg-doctor__name">{e(d["name"])}</h3><p class="bg-doctor__position">{e(d["title"])}</p>'
            f'<ul class="bg-doctor__career">{career}</ul></div></li>')

treat_html = "".join(f'<div class="treat"><h3 class="treat__cat">{e(k)}</h3><ul class="treat__list">' + "".join(f"<li>{e(x)}</li>" for x in v) + "</ul></div>" for k, v in TREATMENTS.items())
def price_table(caption, items, regular=True):
    head = '<tr><th scope="col">시술</th>' + ('<th scope="col">정상가</th><th scope="col">할인가</th>' if regular else '<th scope="col">이벤트가</th>') + '</tr>'
    rows = []
    for i in items:
        note = f'<span class="price__note">{e(i["note"])}</span>' if i["note"] else ""
        pct = f' <span class="price__pct">{i["pct"]}%</span>' if i["pct"] else ""
        if regular:
            reg = f'<s>{won(i["regular"])}</s>' if i["regular"] else "-"
            rows.append(f'<tr><th scope="row">{e(i["name"])}{note}</th><td class="price__reg">{reg}</td><td class="price__now"><strong>{won(i["price"])}</strong>{pct}</td></tr>')
        else:
            rows.append(f'<tr><th scope="row">{e(i["name"])}{note}</th><td class="price__now"><strong>{won(i["price"])}</strong>{pct}</td></tr>')
    return f'<table class="price"><caption>{e(caption)}</caption><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'

dec_html = "".join(f'<section class="price-block"><h3 class="price-block__title">{e(ev["title"])}</h3>{price_table(ev["title"] + " 이벤트가와 할인율", ev["items"], regular=False)}</section>' for ev in DEC_EVENTS)
event_price_html = "".join(f'<details class="price-acc"><summary><h3 class="price-acc__title">{e(g["prog"] if "이벤트" in g["prog"] else g["prog"] + " 이벤트")}</h3><span class="price-acc__count">{len(g["items"])}개</span></summary>{price_table(g["prog"] + " 이벤트 정상가·할인가", g["items"])}</details>' for g in PRICE_GROUPS if g["cat"] == EVENT_CAT)
price_html = "".join(
    f'<details class="price-acc"><summary><h3 class="price-acc__title">{e(c)}</h3><span class="price-acc__count">{sum(len(g["items"]) for g in PRICE_GROUPS if g["cat"] == c)}개</span></summary>'
    + "".join(f'<section class="price-block"><h4 class="price-block__title">{e(g["prog"])}</h4>{price_table(c + " · " + g["prog"] + " 정상가·할인가", g["items"])}</section>' for g in PRICE_GROUPS if g["cat"] == c)
    + "</details>" for c in PRICE_CAT_ORDER)
n_prices = sum(len(g["items"]) for g in PRICE_GROUPS)

hours_html = "".join(f'<div class="bg-hours__item"><dt>{e(h["label"])}</dt><dd><time>{e(h["time"])}</time></dd></div>' for h in HOURS)
faq_html = "".join(f'<div class="faq__item"><h3 class="faq__q">{e(q)}</h3><p class="faq__a">{e(a)}</p></div>' for q, a in FAQ)
CUR = ' aria-current="page"'
branch_html = "".join(f'<li><a href="{SITE}{u}"{CUR if u == "/gangnam/" else ""}>{e(b)}</a></li>' for b, u in BRANCHES)
event_html = "".join(f'<li><a href="{SITE}{u}" hreflang="{l}" lang="{l}">{e(n)}</a></li>' for l, n, u in EVENT_LANGS)
phone_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'

title = f"{C['name']} | 강남역 보톡스·필러·리프팅·제모 가격·이벤트·진료시간·예약"
desc = f"{C['name']}: {C['address_ko']}({C['near']}). 평일 11:00~20:00, 토·일·공휴일 10:00~17:00. 보톡스·리프팅·피부 시술 가격표와 12월 이벤트, 의료진 11명. 예약 {C['phone_display']}."

og_title = f"{C['name']} — 시술 가격·이벤트·진료시간·위치·예약"
og_desc = f"{C['address_ko']}({C['near']}) · 평일 11:00~20:00 · 토·일·공휴일 10:00~17:00 · 예약 {C['phone_display']}"
KEYWORDS = ", ".join(["바로그의원", "바로그의원 강남점", "강남역 의원", "강남역 피부 시술", "Barog Clinic Gangnam"] + CATEGORIES + [x for v in TREATMENTS.values() for x in v][:20])
html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="X-UA-Compatible" content="IE=edge">
<title>{e(title)}</title>
<!-- 기본 SEO -->
<meta name="description" content="{e(desc)}">
<meta name="keywords" content="{e(KEYWORDS)}">
<meta name="author" content="{C['brand']}">
<meta name="publisher" content="{C['brand']}">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
<meta name="googlebot" content="index, follow, max-snippet:-1, max-image-preview:large">
<meta name="Yeti" content="index, follow">
<meta name="content-language" content="ko">
<meta name="date" content="{UPDATED}">
<meta name="last-modified" content="{UPDATED}">
<link rel="canonical" href="{PAGE}">
<link rel="alternate" hreflang="ko-KR" href="{PAGE}">
<link rel="alternate" hreflang="x-default" href="{PAGE}">
<!-- 사이트 검증: 값을 받은 뒤 주석을 풀고 채우세요 -->
<!-- <meta name="google-site-verification" content=""> -->
<!-- <meta name="naver-site-verification" content=""> -->
<!-- Open Graph (카카오톡·페이스북·네이버 공유) -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="{C['brand']}">
<meta property="og:locale" content="ko_KR">
<meta property="og:locale:alternate" content="en_US">
<meta property="og:title" content="{e(og_title)}">
<meta property="og:description" content="{e(og_desc)}">
<meta property="og:url" content="{PAGE}">
<meta property="og:image" content="{C['og_image']}">
<meta property="og:image:secure_url" content="{C['og_image']}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1400">
<meta property="og:image:height" content="787">
<meta property="og:image:alt" content="{C['brand']} 브랜드 이미지">
<meta property="og:updated_time" content="{UPDATED}T00:00:00+09:00">
<meta property="business:contact_data:street_address" content="{e(C['street'])}">
<meta property="business:contact_data:locality" content="{C['region']} {C['locality']}">
<meta property="business:contact_data:country_name" content="대한민국">
<meta property="business:contact_data:phone_number" content="{C['phone_e164']}">
<meta property="business:contact_data:website" content="{PAGE}">
<meta property="place:location:latitude" content="{C['lat']}">
<meta property="place:location:longitude" content="{C['lng']}">
<!-- Twitter / X -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@barog_jp">
<meta name="twitter:title" content="{e(og_title)}">
<meta name="twitter:description" content="{e(og_desc)}">
<meta name="twitter:image" content="{C['og_image']}">
<meta name="twitter:image:alt" content="{C['brand']} 브랜드 이미지">
<!-- 지역 정보 -->
<meta name="geo.region" content="KR-11">
<meta name="geo.placename" content="서울특별시 강남구">
<meta name="geo.position" content="{C['lat']};{C['lng']}">
<meta name="ICBM" content="{C['lat']}, {C['lng']}">
<!-- 모바일·앱 -->
<meta name="theme-color" content="#FFCC00">
<meta name="color-scheme" content="light">
<meta name="format-detection" content="telephone=yes, address=yes">
<meta name="application-name" content="{C['brand']}">
<meta name="apple-mobile-web-app-title" content="{C['brand']}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="icon" href="/favicon.ico?v=1" sizes="32x32">
<link rel="icon" type="image/png" href="/favicon-32.png?v=1" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=1">
<link rel="manifest" href="/site.webmanifest?v=1">
<!-- AI용 요약 -->
<link rel="alternate" type="text/plain" href="{SITE}/llms.txt" title="{C['name']} AI 요약 (llms.txt)">
<link rel="preload" href="assets/fonts/Pretendard-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/Pretendard-Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/tokens.css">
<link rel="stylesheet" href="assets/css/barog.css">
<script type="application/ld+json">
{jsonld}
</script>
</head>
<body>
<a class="skip" href="#main">본문 바로가기</a>
<div class="bg-topbanner"><span>평일 11:00~20:00 · 주말·공휴일 10:00~17:00</span></div>
<header class="site-header">
  <a class="site-header__logo" href="{SITE}/"><img src="{C['logo']}" alt="{C['brand']} (Barog)" width="120" height="43"></a>
  <nav aria-label="강남점 메뉴"><ul class="site-nav">
    <li><a href="#treatments">시술</a></li><li><a href="#events">12월 이벤트</a></li><li><a href="#prices">가격표</a></li><li><a href="#doctors">의료진</a></li><li><a href="#location">오시는 길</a></li><li><a href="#contact">예약·상담</a></li><li><a href="#faq">FAQ</a></li>
  </ul></nav>
</header>

<main id="main">
  <nav class="breadcrumb" aria-label="현재 위치"><ol><li><a href="{SITE}/">{C['brand']}</a></li><li aria-current="page">강남점</li></ol></nav>

  <section class="hero" aria-labelledby="h1">
    <p class="bg-heading__eyebrow">BAROG CLINIC · GANGNAM</p>
    <h1 id="h1" class="hero__title">{C['name']}</h1>
    <p id="summary" class="hero__summary"><strong>{C['name']}</strong>은 <strong>{e(C['address_ko'])}</strong>({e(C['near'])})에 있는 의원입니다. 보톡스·필러·리프팅·피부·제모·비만·안티에이징 시술을 안내하며, <strong>평일 11:00~20:00, 토·일·공휴일 10:00~17:00</strong>에 진료합니다. 예약은 네이버 예약, 카카오톡 채널, 전화 <a href="tel:{C['phone_e164']}">{C['phone_display']}</a>로 할 수 있습니다. 시술별 정상가·할인가와 12월 이벤트 가격은 아래 가격표에 텍스트로 정리했습니다.</p>

    <dl class="facts" aria-label="핵심 정보">
      <div><dt>주소</dt><dd><address>{e(C['address_ko'])}</address></dd></div>
      <div><dt>전화</dt><dd><a href="tel:{C['phone_e164']}">{C['phone_display']}</a></dd></div>
      <div><dt>평일 (월~금)</dt><dd><time>11:00 ~ 20:00</time></dd></div>
      <div><dt>토·일·공휴일</dt><dd><time>10:00 ~ 17:00</time></dd></div>
      <div><dt>의료진</dt><dd>{len(DOCTORS)}명</dd></div>
      <div><dt>외국어 상담</dt><dd>{len(CONTACTS) - 1}개 언어 채널</dd></div>
    </dl>

    <div class="hero__actions">
      <a class="bg-btn bg-btn--primary bg-btn--block" href="{e(C['booking'])}" rel="noopener"><span class="bg-btn__icon">{phone_svg}</span><span>강남점 네이버 예약 바로가기</span></a>
      <div class="grid2">
        <a class="bg-btn bg-btn--gray" href="tel:{C['phone_e164']}">전화 상담 {C['phone_display']}</a>
        <a class="bg-btn bg-btn--gray" href="{SITE}/gangnam/treatment/">시술 바로가기</a>
      </div>
    </div>
  </section>

  <section id="treatments" class="section" aria-labelledby="h-treat">
    <div class="bg-heading"><p class="bg-heading__eyebrow">Treatments</p><h2 id="h-treat" class="bg-heading__title">강남점에서 받을 수 있는 시술은?</h2></div>
    <p class="lead">{C['name']}은 <strong>{', '.join(CATEGORIES)}</strong> 시술을 안내합니다. 아래는 시술 안내 페이지에 등록된 프로그램입니다.</p>
    <div class="treat-grid">{treat_html}</div>
    <a class="bg-btn bg-btn--primary bg-btn--block" href="{SITE}/gangnam/treatment/">강남점 시술 자세히 보기</a>
  </section>

  <section id="events" class="section section--gray" aria-labelledby="h-events">
    <div class="bg-heading"><p class="bg-heading__eyebrow">December Event</p><h2 id="h-events" class="bg-heading__title">강남점 12월 이벤트 (2026.12.01 ~ 12.31)</h2></div>
    <p class="lead"><time datetime="2026-12-01">2026년 12월 1일</time>부터 <time datetime="2026-12-31">12월 31일</time>까지 내원한 고객 대상 이벤트입니다. 표시 가격은 <strong>부가세 별도</strong>이며, '첫시술 이벤트'는 해당 시술을 처음 받는 고객 대상입니다.</p>
    {dec_html}
  </section>

  <section id="event-prices" class="section" aria-labelledby="h-evprice">
    <div class="bg-heading"><p class="bg-heading__eyebrow">Event Programs</p><h2 id="h-evprice" class="bg-heading__title">강남점 시술 이벤트 가격</h2></div>
    <p class="lead">강남점 시술 안내 페이지의 이벤트 프로그램입니다. 항목을 누르면 정상가와 할인가가 펼쳐집니다.</p>
    {event_price_html}
  </section>

  <section id="prices" class="section" aria-labelledby="h-prices">
    <div class="bg-heading"><p class="bg-heading__eyebrow">Price List</p><h2 id="h-prices" class="bg-heading__title">강남점 시술 가격표</h2></div>
    <p class="lead">보톡스·필러·리프팅·피부·안티에이징 시술 {n_prices}개 항목의 정상가와 할인가입니다(시술 안내 페이지 게시 기준, <time datetime="{UPDATED}">{UPDATED.replace('-', '. ')}.</time> 확인). 가격과 이벤트는 바뀔 수 있으니 예약 전에 확인하세요.</p>
    {price_html}
  </section>

  <section id="doctors" class="section section--gray" aria-labelledby="h-doc">
    <div class="bg-heading bg-heading--center bg-heading--main"><h2 id="h-doc" class="bg-heading__title">강남점 의료진 소개</h2><span class="bg-heading__bar" aria-hidden="true"></span></div>
    <p class="lead lead--center">대표원장 박정남, 총괄원장 배근우, 교육원장 주시환, 원장 임상엽을 포함해 <strong>{len(DOCTORS)}명</strong>의 의료진이 진료합니다.</p>
    <ul class="doctor-list">{''.join(doctor(d) for d in DOCTORS)}</ul>
  </section>

  <section id="location" class="section" aria-labelledby="h-loc">
    <div class="bg-heading bg-heading--main"><p class="bg-heading__eyebrow">How to Get Here</p><h2 id="h-loc" class="bg-heading__title">오시는 길과 진료시간</h2></div>
    <div class="grid2 map-btns"><a class="bg-btn bg-btn--gray" href="{e(C['map_google'])}" rel="noopener">Google 지도</a><a class="bg-btn bg-btn--gray" href="{e(C['map_naver'])}" rel="noopener">NAVER 지도</a></div>
    <section class="bg-info"><h3 class="bg-info__title">주소안내</h3><address class="bg-info__text">{e(C['address_ko'])}<br><span lang="en">{e(C['address_en'])}</span></address></section>
    <section class="bg-info"><h3 class="bg-info__title">상담 전화</h3><p class="bg-info__text"><a href="tel:{C['phone_e164']}">{C['phone_display']}</a></p></section>
    <section class="bg-info"><h3 class="bg-info__title">진료시간</h3><dl class="bg-hours">{hours_html}</dl></section>
    <section class="bg-info"><h3 class="bg-info__title">사업자 정보</h3><p class="bg-info__text">대표자: {C['ceo']}<br>사업자등록번호: {C['biz_no']}</p></section>
  </section>

  <section id="contact" class="section" aria-labelledby="h-contact">
    <div class="bg-heading bg-heading--center bg-heading--contact"><h2 id="h-contact" class="bg-heading__title">예약·상담 CONTACT</h2></div>
    <p class="lead lead--center">한국어는 네이버 예약·카카오톡·전화로, 외국어는 언어별 채널로 상담합니다.</p>
    <ul class="contact-list">{''.join(contact_row(c) for c in CONTACTS)}</ul>
    <h3 class="sub">언어별 이벤트 안내</h3>
    <ul class="event-langs">{event_html}</ul>
  </section>

  <section id="faq" class="section" aria-labelledby="h-faq">
    <div class="bg-heading"><p class="bg-heading__eyebrow">FAQ</p><h2 id="h-faq" class="bg-heading__title">자주 묻는 질문</h2></div>
    <div class="faq">{faq_html}</div>
  </section>

  <section class="section" lang="en" aria-labelledby="h-en">
    <div class="bg-heading bg-heading--main"><p class="bg-heading__eyebrow">In English</p><h2 id="h-en" class="bg-heading__title">Barog Clinic Gangnam at a glance</h2></div>
    <p class="lead">Barog Clinic Gangnam is located at {e(C['address_en'])}, near Gangnam Station (Line 2 and Shinbundang Line). Hours: Mon–Fri 11:00–20:00; Sat, Sun and public holidays 10:00–17:00. Phone: {C['phone_e164']}. The clinic offers botox, filler, lifting, skin, hair removal, body contouring and anti-aging treatments, with consultation channels in Chinese, Japanese, English, Thai and Vietnamese (WhatsApp for English).</p>
  </section>

  <section class="section" aria-labelledby="h-branch">
    <div class="bg-heading bg-heading--main"><h2 id="h-branch" class="bg-heading__title">바로그의원 전국 지점</h2></div>
    <ul class="branches">{branch_html}</ul>
  </section>
</main>

<footer class="site-footer">
  <img src="{C['logo']}" alt="{C['brand']}" width="120" height="43" loading="lazy">
  <p>{C['name']} · 대표자 {C['ceo']} · 사업자등록번호 {C['biz_no']}<br>{e(C['address_ko'])} · <a href="tel:{C['phone_e164']}">{C['phone_display']}</a></p>
  <ul class="footer-links"><li><a href="{SITE}/company/">회사소개</a></li><li><a href="{SITE}/terms/">이용약관</a></li><li><a href="{SITE}/privacy/">개인정보처리방침</a></li></ul>
  <p>최종 업데이트: <time datetime="{UPDATED}">{UPDATED.replace('-', '. ')}.</time></p>
  <p>Copyright ©Barog All rights reserved.</p>
</footer>

<nav class="bg-bottomnav" aria-label="빠른 예약"><div class="bg-bottomnav__inner"><a class="bg-bottomnav__item" href="{e(C['booking'])}" rel="noopener"><span class="bg-bottomnav__icon">{phone_svg}</span><span class="bg-bottomnav__label">강남점 예약 바로가기</span></a></div></nav>
</body>
</html>
"""
open(f"{OUT}/index.html", "w").write(html)

# ---------- page stylesheet: design-system components + page layout ----------
comp = open(os.path.join(DS, "components/bundle.css")).read()
page_css = """
/* page layout */
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--mono-ff);color:var(--font-color-base);font-family:var(--font-sans);font-size:14px;line-height:1.5;padding-bottom:96px;word-break:keep-all}
a{color:inherit}
img{max-width:100%;height:auto}
.skip{position:absolute;left:-999px;top:0;background:var(--font-color-base);color:var(--mono-ff);padding:8px 16px;z-index:1000}
.skip:focus{left:0}
.site-header,main,.site-footer{max-width:var(--width-max);margin:0 auto;padding:0 var(--gutter)}
.site-header{display:flex;flex-direction:column;align-items:center;gap:8px;padding-top:12px;padding-bottom:8px;border-bottom:1px solid var(--side-dock-border)}
.site-header__logo img{display:block;width:120px;height:auto}
.site-nav{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 16px;margin:0;padding:0;list-style:none;font-size:14px;font-weight:500}
.site-nav a{display:inline-block;padding:6px 0;text-decoration:none}
.site-nav a:hover,.site-nav a:focus-visible{text-decoration:underline;text-decoration-color:var(--point-color-primary);text-decoration-thickness:3px;text-underline-offset:6px}
.breadcrumb ol{display:flex;gap:6px;margin:16px 0 0;padding:0;list-style:none;font-size:12px;color:var(--mono-1-66)}
.breadcrumb li+li::before{content:"›";margin-right:6px}
.breadcrumb a{text-decoration:none}
.hero{padding:24px 0 8px}
.hero__title{margin:4px 0 12px;font-size:32px;line-height:1.25;font-weight:800;letter-spacing:-0.02em}
.hero__summary{margin:0 0 20px;font-size:16px;line-height:1.7}
.hero__summary a{font-weight:700}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:1px;margin:0 0 20px;background:var(--mono-4-dd);border:1px solid var(--mono-4-dd);border-radius:var(--radius-12);overflow:hidden}
.facts>div{background:var(--mono-ff);padding:12px 14px}
.facts>div:first-child,.facts>div:last-child{grid-column:1/-1}
.facts dt{font-size:12px;font-weight:700;color:var(--mono-1-66);margin-bottom:2px}
.facts dd{margin:0;font-size:15px;font-weight:600}
.facts address{font-style:normal}
.hero__actions{display:flex;flex-direction:column;gap:10px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:var(--gap-tab)}
.section{padding:var(--section-y-sm) 0 0}
.section--gray{background:var(--mono-5-f6);margin:var(--section-y-sm) calc(var(--gutter) * -1) 0;padding:var(--section-y-sm) var(--gutter)}
.lead{margin:12px 0 20px;font-size:15px;line-height:1.7}
.lead--center{text-align:center}
.treat-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:20px}
.treat{background:var(--mono-5-f6);border-radius:var(--radius-12);padding:14px 16px}
.treat__cat{margin:0 0 8px;font-size:15px;font-weight:700;display:flex;align-items:center;gap:8px}
.treat__cat::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--point-color-primary);flex:0 0 auto}
.treat__list{margin:0;padding:0;list-style:none;font-size:13px;line-height:1.7}
.doctor-list{display:flex;flex-direction:column;gap:16px;margin:20px 0 0;padding:0}
.bg-doctor__name{margin:0}
.bg-doctor__career{list-style:none;padding:0;color:var(--mono-1-66)}
.map-btns{margin:20px 0 24px}
.bg-info address{font-style:normal}
.bg-info a{font-weight:600}
.bg-hours__item dt{color:var(--mono-1-66)}
.contact-list{display:flex;flex-direction:column;gap:18px;margin:20px 0 0;padding:0}
.sub{margin:32px 0 12px;font-size:18px;font-weight:700}
.event-langs{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0;padding:0;list-style:none}
.event-langs a{display:flex;align-items:center;justify-content:center;height:var(--control-chip);border:1px solid var(--mono-4-dd);border-radius:var(--radius-6);font-size:12px;font-weight:600;text-decoration:none}
.event-langs a:hover,.event-langs a:focus-visible{background:var(--point-color-primary);border-color:var(--point-color-primary)}
.faq{margin-top:16px;border-top:1px solid var(--mono-4-dd)}
.faq__item{padding:16px 0;border-bottom:1px solid var(--mono-4-dd)}
.faq__q{margin:0 0 6px;font-size:16px;line-height:1.5;font-weight:700;display:flex;gap:8px}
.faq__q::before{content:"Q";color:var(--font-color-base);background:var(--point-color-primary);border-radius:var(--radius-4);font-size:12px;font-weight:800;width:20px;height:20px;display:inline-flex;align-items:center;justify-content:center;flex:0 0 auto;margin-top:2px}
.faq__a{margin:0;padding-left:28px;font-size:15px;line-height:1.7}
.branches{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:16px 0 0;padding:0;list-style:none}
.branches a{display:flex;align-items:center;justify-content:center;min-height:40px;padding:0 4px;background:var(--mono-5-f6);border-radius:var(--radius-8);font-size:13px;font-weight:500;text-decoration:none;text-align:center}
.branches a[aria-current]{background:var(--point-color-primary);font-weight:700}
.site-footer{margin-top:var(--section-y-sm);padding-top:32px;padding-bottom:32px;border-top:1px solid var(--side-dock-border);font-size:12px;line-height:1.7;color:var(--mono-1-66)}
.site-footer img{width:120px;height:auto;margin-bottom:12px}
.site-footer p{margin:0 0 8px}
.footer-links{display:flex;gap:12px;margin:0 0 8px;padding:0;list-style:none}
.footer-links a{text-decoration:none}
.bg-bottomnav{position:fixed;left:0;right:0;bottom:0;z-index:999;padding-bottom:calc(10px + env(safe-area-inset-bottom,0px))}
.bg-topbanner{text-align:center}
.price-block{margin:0 0 18px}
.price-block__title{margin:0 0 8px;font-size:16px;font-weight:700}
.price{width:100%;border-collapse:collapse;font-size:13px;background:#fff;border-radius:var(--radius-8);overflow:hidden}
.price caption{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.price th,.price td{padding:9px 6px;border-bottom:1px solid var(--mono-4-dd);text-align:left;vertical-align:top}
.price thead th{background:var(--mono-5-f6);font-size:12px;color:var(--mono-1-66);font-weight:600}
.price tbody th{font-weight:600}
.price td{white-space:nowrap;text-align:right;font-variant-numeric:tabular-nums}
.price th:first-child{padding-left:10px;word-break:keep-all;overflow-wrap:anywhere}
.price td:last-child{padding-right:10px}
.price thead th:not(:first-child){text-align:right}
.price__note{display:block;font-weight:400;font-size:12px;color:var(--mono-1-66);margin-top:2px}
.price__reg s{color:var(--mono-1-66)}
.price__pct{display:block;font-size:12px;font-weight:700;color:var(--font-color-base)}
.price-acc{border:1px solid var(--mono-4-dd);border-radius:var(--radius-12);margin:0 0 10px;background:#fff;overflow:hidden}
.price-acc>summary{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:14px 16px;cursor:pointer;list-style:none}
.price-acc>summary::-webkit-details-marker{display:none}
.price-acc>summary::after{content:"+";font-size:20px;font-weight:700;line-height:1}
.price-acc[open]>summary::after{content:"−"}
.price-acc__title{margin:0;font-size:16px;font-weight:700;flex:1}
.price-acc__count{font-size:12px;color:var(--mono-1-66)}
.price-acc>.price,.price-acc>.price-block{margin:0 10px 14px}
.price-acc>.price{width:calc(100% - 20px)}
@media (min-width:768px){.section{padding-top:var(--section-y)}.hero__title{font-size:36px}}
@media (max-width:360px){.treat-grid{grid-template-columns:1fr}.branches{grid-template-columns:repeat(3,1fr)}}
"""
open(f"{OUT}/assets/css/barog.css", "w").write("/* 바로그의원 — design-system components (bundle.css) + page layout */\n" + comp + page_css)

# ---------- llms.txt ----------
llms = [f"# {C['brand']} {C['name'].split()[-1]} ({C['name_en']})", "",
        f"> {C['name']}은 {C['address_ko']}({C['near']})에 있는 의원입니다. 보톡스·필러·리프팅·피부·제모·비만·안티에이징 시술을 안내하며, 평일 11:00~20:00, 토·일·공휴일 10:00~17:00에 진료합니다.", "",
        f"최종 업데이트: {UPDATED}", "",
        "## 기본 정보", "",
        f"- 이름: {C['name']} ({C['name_en']})",
        f"- 주소: {C['address_ko']} / {C['address_en']}",
        f"- 위치: {C['near']} (위도 {C['lat']}, 경도 {C['lng']})",
        f"- 전화: {C['phone_display']} ({C['phone_e164']})",
        *[f"- 진료시간 {h['label']}: {h['time']}" for h in HOURS],
        f"- 대표자: {C['ceo']} / 사업자등록번호: {C['biz_no']}",
        f"- 예약: 네이버 예약 {C['booking']}", "",
        "## 시술", "",
        *[f"- {k}: {', '.join(v)}" for k, v in TREATMENTS.items()],
        f"- 자세히: {SITE}/gangnam/treatment/", "",
        "## 12월 이벤트 (2026-12-01 ~ 2026-12-31, 기간 내 내원 고객, 부가세 별도)", "",
        *[ln for ev in DEC_EVENTS for ln in ([f"### {ev['title']}"] + [f"- {i['name']}" + (f" ({i['note']})" if i['note'] else "") + f": {won(i['price'])}" + (f" ({i['pct']}% 할인)" if i['pct'] else "") for i in ev['items']] + [""])],
        "## 시술 가격표 (정상가 → 할인가)", "",
        *[ln for g in PRICE_GROUPS for ln in ([f"### {g['cat']} · {g['prog']}"] + [f"- {i['name']}" + (f" ({i['note']})" if i['note'] else "") + ": " + (f"{won(i['regular'])} → " if i['regular'] else "") + won(i['price']) + (f" ({i['pct']}% 할인)" if i['pct'] else "") for i in g['items']] + [""])],
        f"## 의료진 ({len(DOCTORS)}명)", "",
        *[f"- {d['name']} ({d['title']}): {' / '.join(d['career'])}" for d in DOCTORS], "",
        "## 예약·상담 채널", "",
        *[f"- {c['name']}: " + ", ".join(f"{l['label']} {l['href']}" for l in c["links"]) for c in CONTACTS], "",
        "## 자주 묻는 질문", "",
        *[f"### {q}\n{a}\n" for q, a in FAQ],
        "## 링크", "",
        f"- [강남점 홈]({PAGE})",
        f"- [강남점 시술 안내]({SITE}/gangnam/treatment/)",
        *[f"- [강남점 이벤트 {n}]({SITE}{u})" for l, n, u in EVENT_LANGS],
        f"- [바로그의원 전체 지점]({SITE}/)", ""]
open(f"{OUT}/llms.txt", "w").write("\n".join(llms))

print("built", OUT)
