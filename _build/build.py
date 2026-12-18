"""Build the 바로그의원 강남점 AEO/GEO homepage from data.py + the design system tokens."""
import json, os, shutil, sys
from html import escape as e
sys.path.insert(0, os.path.dirname(__file__))
from data import *  # noqa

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
all_treatments = [x for v in TREATMENTS.values() for x in v]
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
jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1).replace("</", "<\\/")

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
hours_html = "".join(f'<div class="bg-hours__item"><dt>{e(h["label"])}</dt><dd><time>{e(h["time"])}</time></dd></div>' for h in HOURS)
faq_html = "".join(f'<div class="faq__item"><h3 class="faq__q">{e(q)}</h3><p class="faq__a">{e(a)}</p></div>' for q, a in FAQ)
CUR = ' aria-current="page"'
branch_html = "".join(f'<li><a href="{SITE}{u}"{CUR if u == "/gangnam/" else ""}>{e(b)}</a></li>' for b, u in BRANCHES)
event_html = "".join(f'<li><a href="{SITE}{u}" hreflang="{l}" lang="{l}">{e(n)}</a></li>' for l, n, u in EVENT_LANGS)
phone_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'

title = f"{C['name']} | 강남역 보톡스·필러·리프팅·제모 — 진료시간·위치·예약"
desc = f"{C['name']}: {C['address_ko']}({C['near']}). 평일 11:00~20:00, 토·일·공휴일 10:00~17:00. 의료진 11명, 네이버 예약·카카오톡·전화 {C['phone_display']}. 中文·日本語·English·ภาษาไทย·Tiếng Việt 상담."

html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{PAGE}">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{C['brand']}">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{e(C['name'])} — 진료시간·위치·의료진·예약">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{PAGE}">
<meta property="og:image" content="{C['og_image']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="KR-11">
<meta name="geo.placename" content="서울특별시 강남구">
<meta name="geo.position" content="{C['lat']};{C['lng']}">
<meta name="ICBM" content="{C['lat']}, {C['lng']}">
<link rel="alternate" type="text/plain" href="{SITE}/llms.txt" title="LLM 요약">
<link rel="icon" href="/favicon.ico?v=1">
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
    <li><a href="#treatments">시술</a></li><li><a href="#doctors">의료진</a></li><li><a href="#location">오시는 길</a></li><li><a href="#contact">예약·상담</a></li><li><a href="#faq">FAQ</a></li>
  </ul></nav>
</header>

<main id="main">
  <nav class="breadcrumb" aria-label="현재 위치"><ol><li><a href="{SITE}/">{C['brand']}</a></li><li aria-current="page">강남점</li></ol></nav>

  <section class="hero" aria-labelledby="h1">
    <p class="bg-heading__eyebrow">BAROG CLINIC · GANGNAM</p>
    <h1 id="h1" class="hero__title">{C['name']}</h1>
    <p id="summary" class="hero__summary"><strong>{C['name']}</strong>은 <strong>{e(C['address_ko'])}</strong>({e(C['near'])})에 있는 의원입니다. 보톡스·필러·리프팅·피부·제모·비만·안티에이징 시술을 안내하며, <strong>평일 11:00~20:00, 토·일·공휴일 10:00~17:00</strong>에 진료합니다. 예약은 네이버 예약, 카카오톡 채널, 전화 <a href="tel:{C['phone_e164']}">{C['phone_display']}</a>로 할 수 있습니다.</p>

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
