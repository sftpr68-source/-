# 바로그의원 강남점 — single source of facts (from barogclinic.com/gangnam/, 2026-12-18)
UPDATED = "2026-12-18"
SITE = "https://barogclinic.com"
PAGE = SITE + "/gangnam/"
ASSET = SITE + "/assets/img"

CLINIC = {
    "name": "바로그의원 강남점",
    "name_en": "Barog Clinic Gangnam",
    "brand": "바로그의원",
    "brand_en": "Barog Clinic",
    "street": "강남대로 410, 우신빌딩 2~3층",
    "locality": "강남구",
    "region": "서울특별시",
    "address_ko": "서울 강남구 강남대로 410, 우신빌딩 2~3층",
    "address_en": "2F–3F Wooshin Building, 410 Gangnam-daero, Gangnam-gu, Seoul, Republic of Korea",
    "near": "강남역(2호선·신분당선) 인근",
    "lat": 37.4994122,
    "lng": 127.027266,
    "phone_display": "02.565.7779",
    "phone_e164": "+82-2-565-7779",
    "ceo": "박정남",
    "biz_no": "311-14-83854",
    "booking": "https://m.booking.naver.com/booking/13/bizes/932838?theme=place&lang=ko&area=pll",
    "map_naver": "https://map.naver.com/p/search/%EB%B0%94%EB%A1%9C%EA%B7%B8%EC%9D%98%EC%9B%90/place/1542495109",
    "map_google": "https://www.google.com/maps/place/%EB%B0%94%EB%A1%9C%EA%B7%B8%EC%9D%98%EC%9B%90+%EA%B0%95%EB%82%A8(barog+Clinic,+Gangnam)/data=!4m6!3m5!1s0x357ca1902d77f085:0x74095bc679876bb!8m2!3d37.4994122!4d127.027266!16s%2Fg%2F11vxpf5bcn",
    "logo": ASSET + "/logo/barog-logo.png",
    "og_image": ASSET + "/brand/barog-brand-story.png",
}

HOURS = [
    {"label": "평일 (월 ~ 금)", "label_en": "Mon–Fri", "time": "11:00 ~ 20:00", "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "open": "11:00", "close": "20:00"},
    {"label": "토 · 일 · 공휴일", "label_en": "Sat, Sun & public holidays", "time": "10:00 ~ 17:00", "days": ["Saturday", "Sunday", "PublicHolidays"], "open": "10:00", "close": "17:00"},
]

CATEGORIES = ["보톡스", "필러", "리프팅", "피부", "제모", "비만", "안티에이징"]

from prices import PRICE_GROUPS, DEC_EVENTS, EVENT_CAT  # noqa: E402

# Categories and programs as the treatment page's own price sheets group them (image alt text + sheet titles).
PRICE_CAT_ORDER = ["보톡스", "필러", "리프팅", "피부", "안티에이징"]
TREATMENTS = {c: [g["prog"] for g in PRICE_GROUPS if g["cat"] == c] for c in PRICE_CAT_ORDER}
TREATMENTS["제모"] = ["아포지 플러스 남성 제모", "아포지 플러스 여성 제모"]
TREATMENTS["체형·비만"] = ["온다 바디", "바디슬림컷주사", "바디파워슬림컷주사", "비만치료 약처방"]
TREATMENTS["이벤트 프로그램"] = [g["prog"] for g in PRICE_GROUPS if g["cat"] == EVENT_CAT]

D = ASSET + "/branches/gangnam/doctor/"
DOCTORS = [
    {"name": "박정남", "title": "강남점 대표원장", "photo": D + "barog-gangnam-doctor-01.jpg", "career": ["현) 바로그의원 강남점 대표원장", "전) 더뉴의원 서면점 대표원장", "대한 미용성형 레이저의학회 정회원", "대한 비만연구의사회 정회원"]},
    {"name": "배근우", "title": "강남점 총괄원장", "photo": D + "barog-gangnam-doctor-02.jpg", "career": ["현) 바로그의원 총괄원장", "연세대학교 학사", "건국대학교 의학석사", "대한미용성형레이저의학회 정회원", "대한임상미용학회 정회원", "한국피부비만성형학회 정회원", "대한필러학회 정회원"]},
    {"name": "주시환", "title": "강남점 교육원장", "photo": D + "barog-gangnam-doctor-06.jpg", "career": ["현) 바로그의원 교육원장", "동아대학교 의학 학사", "대한미용성형레이저의학회 정회원", "대한임상미용학회 정회원", "한국피부비만성형학회 정회원", "대한필러학회 정회원"]},
    {"name": "임상엽", "title": "강남점 원장", "photo": D + "barog-gangnam-doctor-10.webp", "career": ["현) 바로그 의원 강남점 원장", "전) 플랜에스의원 부원장", "고려대학교 학사", "건국대학교 의학전문대학원 석사", "건국대병원 인턴 수료", "대한미용성형레이저의학회 정회원", "대한임상미용학회 정회원", "한국피부비만성형학회 정회원"]},
    {"name": "정진이", "title": "강남점 부원장", "photo": D + "barog-gangnam-doctor-03.jpg", "career": ["현) 바로그 의원 강남점 부원장", "전) 바로그 의원 진주점 부원장", "전) 연세희망피부과 부원장", "이화여자대학교 학사", "조선대학교 의학전문대학원 석사", "가정의학과 전문의"]},
    {"name": "김성환", "title": "강남점 부원장", "photo": D + "barog-gangnam-doctor-09.webp", "career": ["현) 바로그 의원 강남점 부원장", "연세대학교 학사", "건국대학교 의학전문대학원 석사", "건국대병원 인턴 수료", "대한 미용성형레이저의학회 정회원", "대한 임상미용학회 정회원", "한국 피부 비만성형학회 정회원", "대한 필러학회 정회원"]},
    {"name": "박승우", "title": "강남점 부원장", "photo": None, "career": ["현) 바로그 의원 강남점 부원장", "전) 메이퓨어의원 평내호평점 부원장", "전) 쁨의원 동성로점 부원장", "영남대학교 병원 인턴 수료", "영남대학교 의과대학 학사", "대한 미용성형레이저의학회 정회원", "대한 임상미용학회 정회원", "한국 피부 비만성형학회 정회원"]},
    {"name": "최근호", "title": "강남점 부원장", "photo": D + "barog-gangnam-doctor-04.jpg", "career": ["현) 바로그의원 강남점 부원장"]},
    {"name": "함준한", "title": "강남점 부원장", "photo": D + "barog-gangnam-doctor-05.jpg", "career": ["현) 바로그의원 강남점 부원장"]},
    {"name": "박기성", "title": "강남점 부원장", "photo": D + "barog-gangnam-doctor-07.jpg", "career": ["현) 바로그의원 강남점 부원장"]},
    {"name": "윤혁기", "title": "강남점 부원장", "photo": D + "barog-gangnam-doctor-08.jpg", "career": ["현) 바로그의원 강남점 부원장"]},
]

S = ASSET + "/sns/barog-sns-"
F = ASSET + "/flags/barog-flag-"
CONTACTS = [
    {"lang": "ko", "name": "한국어", "flag": F + "korean.png", "links": [
        {"label": "네이버 예약", "icon": S + "naver.svg", "href": CLINIC["booking"]},
        {"label": "카카오톡 채널", "icon": S + "kakao.svg", "href": "https://pf.kakao.com/_RaIBxj"},
        {"label": "인스타그램", "icon": S + "instagram.svg", "href": "https://www.instagram.com/barog.global/"}]},
    {"lang": "zh-Hant", "name": "中文（繁體）", "flag": F + "taiwanese.png", "links": [
        {"label": "LINE", "icon": S + "line.svg", "href": "https://lin.ee/igAvj5a"},
        {"label": "Facebook", "icon": S + "facebook.svg", "href": "https://www.facebook.com/profile.php?id=61576693481399"},
        {"label": "Instagram", "icon": S + "instagram.svg", "href": "https://www.instagram.com/barog_cn/"}]},
    {"lang": "zh-Hans", "name": "中文（简体）", "flag": F + "chinese.png", "links": [
        {"label": "WeChat", "icon": S + "wechat.svg", "href": SITE + "/gangnam/wechat/"}]},
    {"lang": "ja", "name": "日本語", "flag": F + "japanese.png", "links": [
        {"label": "LINE", "icon": S + "line.svg", "href": "https://lin.ee/XzFsxJN"},
        {"label": "X", "icon": S + "x.svg", "href": "https://x.com/barog_jp"},
        {"label": "Instagram", "icon": S + "instagram.svg", "href": "https://www.instagram.com/barog.global/"}]},
    {"lang": "en", "name": "English", "flag": F + "english.png", "links": [
        {"label": "WhatsApp", "icon": S + "whatsapp.svg", "href": "https://api.whatsapp.com/send?phone=821030778597"},
        {"label": "Instagram", "icon": S + "instagram.svg", "href": "https://www.instagram.com/barog.global/"}]},
    {"lang": "th", "name": "ภาษาไทย", "flag": F + "thai.png", "links": [
        {"label": "LINE", "icon": S + "line.svg", "href": "https://line.me/R/ti/p/@344aqvwt"},
        {"label": "Facebook", "icon": S + "facebook.svg", "href": "https://www.facebook.com/gangnambarog.th"},
        {"label": "Instagram", "icon": S + "instagram.svg", "href": "https://www.instagram.com/barog.th/"}]},
    {"lang": "vi", "name": "Tiếng Việt", "flag": F + "vietnamese.png", "links": [
        {"label": "Zalo", "icon": S + "zalo.svg", "href": SITE + "/gangnam/zalo/"}]},
]

EVENT_LANGS = [("ko", "한국어", "/gangnam/event/ko/"), ("zh", "中文", "/gangnam/event/zh/"), ("ja", "日本語", "/gangnam/event/ja/"), ("en", "English", "/gangnam/event/en/"), ("th", "ภาษาไทย", "/gangnam/event/th/")]

BRANCHES = [("서면점", "/seomyeon/"), ("덕천점", "/deokcheon/"), ("해운대점", "/haeundae/"), ("동성로점", "/dongseong-ro/"), ("발산점", "/balsan/"), ("강릉점", "/gangneung/"), ("하단점", "/hadan/"), ("강남점", "/gangnam/"), ("포항점", "/pohang/"), ("구미점", "/gumi/"), ("울산점", "/ulsan/"), ("거제점", "/geoje/"), ("진해점", "/jinhae/"), ("유성점", "/yuseong/"), ("이천점", "/icheon/"), ("아산점", "/asan/"), ("부천점", "/bucheon/"), ("진주점", "/jinju/"), ("울산동구점", "/ulsan-donggu/"), ("평택점", "/pyeongtaek/")]

FOREIGN_LANGS = "中文(繁體·简体), 日本語, English, ภาษาไทย, Tiếng Việt"

FAQ = [
    ("바로그의원 강남점은 어디에 있나요?",
     f"서울 강남구 강남대로 410, 우신빌딩 2~3층에 있습니다. 강남역(2호선·신분당선) 인근이며, 네이버 지도와 구글 지도에서 '바로그의원 강남'으로 찾을 수 있습니다."),
    ("바로그의원 강남점 진료시간은 어떻게 되나요?",
     "평일(월~금)은 11:00부터 20:00까지, 토요일·일요일·공휴일은 10:00부터 17:00까지 진료합니다."),
    ("주말이나 공휴일에도 진료하나요?",
     "네. 토요일, 일요일, 공휴일에도 10:00부터 17:00까지 진료합니다."),
    ("예약은 어떻게 하나요?",
     "네이버 예약, 카카오톡 채널, 전화(02.565.7779)로 예약·상담할 수 있습니다. 외국어 상담은 LINE, WhatsApp, WeChat, Zalo 등 언어별 채널을 이용합니다."),
    ("외국어로 상담할 수 있나요?",
     f"강남점은 한국어 외에 {FOREIGN_LANGS} 상담 채널을 운영합니다. 언어별 연락처는 이 페이지의 '예약·상담' 항목에 있습니다."),
    ("바로그의원 강남점에서는 어떤 시술을 하나요?",
     "보톡스(보툴렉스·앨러간·제오민·코어톡스·하이톡스, 윤곽주사), 필러, 리프팅(울쎄라피프라임, 써마지, 올리지오, 인모드, 슈링크·슈링크 유니버스, 더블로 골드, 온다, 티타늄, 실리프팅), 피부(토닝, 피코토닝, 듀얼토닝, ALL KILL레이저 프로그램, 여드름 관리), 안티에이징(리쥬란 힐러, 뉴라덤, 필로르가135), 아포지 플러스 제모, 체형·비만 시술을 안내합니다. 시술별 가격은 이 페이지의 '시술 가격표'에 있습니다."),
    ("바로그의원 강남점 시술 가격은 얼마인가요?",
     "강남점 시술 안내 페이지에 게시된 가격 기준으로, 울쎄라피프라임 100샷 350,000원, 써마지 300샷 1,390,000원, 올리지오 100샷 150,000원, 슈링크 유니버스 100샷 60,000원, 리쥬란 힐러 2cc 230,000원, 사각턱 보톡스(코어톡스) 60,000원입니다. 전체 정상가·할인가는 이 페이지의 '시술 가격표'와 '시술 이벤트 가격'에 정리되어 있습니다. 가격과 이벤트는 바뀔 수 있으니 예약 전에 확인하세요."),
    ("바로그의원 강남점 12월 이벤트는 무엇이 있나요?",
     "2026년 12월 1일부터 12월 31일까지 내원한 고객 대상 이벤트입니다. 예를 들어 토닝 1회 5,000원, 미간보톡스 1,000원, 슈링크 100샷 9,900원(첫 시술 이벤트), 99 이벤트(착색토닝 5회 99,000원 등), 아포지 플러스 제모 '5회 가격에 10회 시술'이 있습니다. 12월 이벤트 가격은 부가세 별도로 표기되어 있습니다."),
    ("강남점 의료진은 몇 명인가요?",
     "의료진은 대표원장 박정남, 총괄원장 배근우, 교육원장 주시환, 원장 임상엽을 포함해 11명입니다."),
    ("바로그의원은 강남점 말고 다른 지점도 있나요?",
     "네. 강남점을 포함해 전국 20개 지점(서면, 덕천, 해운대, 동성로, 발산, 강릉, 하단, 포항, 구미, 울산, 거제, 진해, 유성, 이천, 아산, 부천, 진주, 울산동구, 평택, 강남)을 운영합니다. 지점 목록은 페이지 하단에 있습니다."),
]
