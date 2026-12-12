#!/usr/bin/env python3
"""Builds the دفتر shop as a static catalog.

Content lives in content.json (sections + products). Adding a product is one
entry there; adding a section is one entry in "sections". Every page, the
sitemap and the JSON-LD are generated from that data.
"""
import html
import json
import os
import shutil
from urllib.parse import quote

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")
ASSETS = os.path.join(ROOT, "assets")
DOWN = "/downloads"

DATA = json.load(open(os.path.join(ROOT, "content.json"), encoding="utf-8"))
LINKS = json.load(open(os.path.join(ROOT, "links.json"), encoding="utf-8"))
SHOP = DATA["shop"]
BASE = SHOP["base"]
SECTIONS = DATA["sections"]
PRODUCTS = DATA["products"]
TODAY = "2026-12-12"

AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def ar(n):
    return str(n).translate(AR)


def e(s):
    return html.escape(str(s), quote=True)


def money(p):
    return '%s <small>ج.م</small>' % ar(p)


def wa(key):
    return LINKS[key]["target"]


# Orders go through Telegram once the shop's @username is set here (one line in
# content.json: shop.telegram_username). Until then the primary button falls back
# to WhatsApp so the site never ships a dead t.me link.
TG_USER = (SHOP.get("telegram_username") or "").strip()
TG_OK = bool(TG_USER) and "PLACEHOLDER" not in TG_USER.upper() and "PUT_" not in TG_USER.upper()
TG_URL = "https://t.me/%s" % TG_USER if TG_OK else ""


def tg_link(start=None):
    """Bot deep link: ?start=<key> for a product, bare link for everything else."""
    if not TG_OK:
        return wa("general")
    if start:
        return "%s?start=%s" % (TG_URL, quote(str(start), safe=""))
    return TG_URL


CH_NAME = "تيليجرام" if TG_OK else "واتساب"
CH_URL = tg_link()
CH_CLS = "tg" if TG_OK else "wa"
CH_ICON = "tg" if TG_OK else "wa"


def products_in(sid):
    return [p for p in PRODUCTS if p["section"] == sid]


def section_of(pid):
    for s in SECTIONS:
        if s["id"] == pid:
            return s
    return None


ICONS = {
    "book": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5.6A2.6 2.6 0 0 1 6.6 3H19v15.4H6.6A2.6 2.6 0 0 0 4 21z"/><path d="M4 5.6V21"/><path d="M9.4 8.4h5.6"/></svg>',
    "cal": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3.6" y="5.2" width="16.8" height="15.2" rx="2.6"/><path d="M3.6 9.6h16.8M8.2 3v4M15.8 3v4"/><path d="M7.6 13.4h3M13.4 13.4h3M7.6 17h3"/></svg>',
    "doc": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3.4H7.6a2 2 0 0 0-2 2v13.2a2 2 0 0 0 2 2h8.8a2 2 0 0 0 2-2V8z"/><path d="M14 3.4V8h4.4"/><path d="M9.2 12.6h5.6M9.2 16h3.8"/></svg>',
    "pen": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3.6" y="4.6" width="16.8" height="14.8" rx="2.6"/><path d="M3.6 16.2l4.6-4.4 3.4 3.2 3-2.8 5.8 5.4"/><circle cx="9" cy="9.2" r="1.5"/></svg>',
    "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="10.6" cy="10.6" r="6.4"/><path d="M15.4 15.4L20 20"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2.1c-5.42 0-9.83 4.4-9.83 9.83 0 1.73.45 3.43 1.32 4.92L2.1 21.9l5.19-1.35a9.83 9.83 0 0 0 4.75 1.21h.01c5.42 0 9.83-4.41 9.83-9.83S17.46 2.1 12.04 2.1Zm0 17.94h-.01a8.2 8.2 0 0 1-4.16-1.14l-.3-.18-3.08.8.83-3-.2-.31a8.16 8.16 0 0 1-1.25-4.35 8.19 8.19 0 0 1 8.18-8.17c2.18 0 4.23.85 5.77 2.4a8.11 8.11 0 0 1 2.39 5.78 8.19 8.19 0 0 1-8.17 8.17Zm4.49-6.12c-.25-.12-1.46-.72-1.68-.8-.23-.09-.39-.13-.55.12-.16.25-.63.8-.78.97-.14.16-.29.18-.53.06-.25-.12-1.05-.39-2-1.23-.74-.66-1.23-1.47-1.38-1.72-.14-.25-.01-.38.11-.5.11-.11.25-.29.37-.43.12-.15.16-.25.25-.41.08-.16.04-.31-.02-.43-.06-.12-.55-1.33-.76-1.82-.2-.48-.4-.42-.55-.42h-.47c-.16 0-.42.06-.64.31-.22.25-.84.82-.84 2s.86 2.32.98 2.48c.12.16 1.69 2.59 4.1 3.63.57.25 1.02.4 1.37.51.58.18 1.1.16 1.52.1.46-.07 1.42-.58 1.62-1.14.2-.56.2-1.04.14-1.14-.06-.1-.22-.16-.47-.28Z"/></svg>',
    "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 12.5l4.6 4.6L19.5 6.8"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 6l-6 6 6 6"/></svg>',
    "tg": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.6 4.4 18.9 19c-.2 1-.8 1.2-1.6.8l-4.4-3.3-2.1 2c-.2.2-.4.4-.9.4l.3-4.4 8-7.2c.3-.3.1-.5-.5-.2L7.6 13l-4.2-1.3c-.9-.3-.9-.9.2-1.3l16.5-6.4c.8-.3 1.5.2 1.5 1.4Z"/></svg>',
}


def product_wa(p):
    return LINKS.get(p.get("wa_key", "product_tasees"), LINKS["general"])["target"]


def order_buttons(p):
    if TG_OK:
        return (
            '<a class="btn btn-tg" href="%s" rel="noopener">%s<span>اطلبه على تيليجرام</span></a>'
            % (tg_link(p.get("tg_start")), ICONS["tg"])
        )
    return '<a class="btn btn-wa" href="%s" rel="noopener">%s<span>اطلبه على واتساب</span></a>' % (
        product_wa(p), ICONS["wa"]
    )


def head(title, desc, canonical, og_image, jsonld=None, robots="index,follow", extra=""):
    ld = ""
    if jsonld:
        ld = '<script type="application/ld+json">%s</script>\n' % json.dumps(
            jsonld, ensure_ascii=False, separators=(",", ":")
        )
    gsc = ""
    if SHOP.get("gsc_token"):
        gsc = '<meta name="google-site-verification" content="%s">\n' % e(SHOP["gsc_token"])
    return """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="{robots}">
{gsc}<meta property="og:type" content="website">
<meta property="og:site_name" content="دفتر">
<meta property="og:locale" content="ar_EG">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1b2a4a">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap">
<link rel="stylesheet" href="style.css">
{ld}{extra}</head>
<body>
<a class="skip" href="#main">تخطَّ إلى المحتوى</a>
""".format(
        title=e(title), desc=e(desc), canonical=e(canonical), robots=e(robots),
        og=e(og_image), gsc=gsc, ld=ld, extra=extra,
    )


def header(active=None, grid=False):
    chips = ['<a class="chip%s" href="index.html">كل المنتجات</a>' % (" on" if active == "all" else "")]
    for s in SECTIONS:
        chips.append(
            '<a class="chip%s" href="qism-%s.html">%s</a>'
            % (" on" if active == s["id"] else "", s["id"], e(s["name"]))
        )
    form_action = "index.html"
    return """<header class="top">
  <div class="wrap topbar">
    <a class="brand" href="index.html" aria-label="دفتر — الصفحة الرئيسية">
      <span class="logo" aria-hidden="true">د</span>
      <span class="brandtext"><strong>دفتر</strong><small>ملفات رقمية</small></span>
    </a>
    <form class="search" role="search" action="{action}" method="get">
      <label class="sr" for="q" hidden>ابحث في المنتجات</label>
      <input type="search" id="q" name="q" placeholder="دوّر على ملف أو قسم…" autocomplete="off">
      <button type="submit" aria-label="ابحث">{searchicon}</button>
    </form>
    <a class="wa-top {chcls}" href="{churl}" rel="noopener">{waicon}<span>{chname}</span></a>
  </div>
  <nav class="chips" aria-label="الأقسام"><div class="wrap chipsrow">{chips}</div></nav>
</header>
<main id="main">
""".format(action=form_action, searchicon=ICONS["search"], churl=CH_URL,
           chcls=CH_CLS, chname=CH_NAME, waicon=ICONS[CH_ICON], chips="".join(chips))


def footer():
    links = "".join(
        '<li><a href="qism-%s.html">%s</a></li>' % (s["id"], e(s["name"])) for s in SECTIONS
    )
    return """</main>
<footer class="foot">
  <div class="wrap">
    <div class="footgrid">
      <div>
        <div class="fbrand"><span class="logo" aria-hidden="true">د</span><strong>دفتر</strong></div>
        <p>متجر ملفات رقمية بالعربي: أوراق عمل تعليمية، مفكرات تنظيم، قوالب سيرة ذاتية وتصميم. تختار، تحوّل على فودافون كاش، والملف يوصلك على {ch}.</p>
      </div>
      <div>
        <h4>الأقسام</h4>
        <ul>{links}</ul>
      </div>
      <div>
        <h4>المتجر</h4>
        <ul>
          <li><a href="index.html">كل المنتجات</a></li>
          <li><a href="shurut.html">الشروط والأحكام</a></li>
          <li><a href="{churl}" rel="noopener">اطلب على {ch}</a></li>
          <li><span style="opacity:.7">فودافون كاش: <span dir="ltr">{vf}</span></span></li>
        </ul>
      </div>
    </div>
    <div class="bottom">
      <span>دفتر © {year} — كل الحقوق محفوظة.</span>
      <span>الدفع فودافون كاش · الاستلام على {ch}</span>
    </div>
  </div>
</footer>
<script src="app.js" defer></script>
</body>
</html>
""".format(links=links, churl=CH_URL, ch=CH_NAME, vf=e(SHOP["vodafone"]), year=ar(2026))


def card(p):
    s = section_of(p["section"])
    search = " ".join([p["card_name"], p["short"], s["name"], p.get("badge", "")])
    return """<article class="card" data-s="{s}">
  <a href="p-{pid}.html">
    <div class="thumb">
      <img src="{cover}" alt="{alt}" width="900" height="1125" loading="lazy">
      <span class="badge">{badge}</span>
    </div>
    <div class="cardbody">
      <h3>{name}</h3>
      <p>{short}</p>
      <div class="pricerow"><span class="price">{price}</span><span class="more">التفاصيل</span></div>
    </div>
  </a>
</article>""".format(
        s=e(search), pid=p["id"], cover=p["cover"], alt=e(p["cover_alt"]),
        badge=e(p.get("badge", "PDF")), name=e(p["card_name"]), short=e(p["short"]),
        price=money(p["price"]),
    )


def section_card(s):
    n = len(products_in(s["id"]))
    label = "%s منتج" % ar(n) if n else "لسه بيتجهز"
    if n == 1:
        label = "منتج واحد"
    return """<a class="seccard" href="qism-{sid}.html">
  <span class="ico" aria-hidden="true">{icon}</span>
  <h3>{name}</h3>
  <p>{blurb}</p>
  <span class="n">{label}</span>
</a>""".format(sid=s["id"], icon=ICONS[s["icon"]], name=e(s["name"]),
                blurb=e(s["blurb"]), label=label)


def help_card():
    return """<div class="helpcard">
  <h3>مش لاقي اللي بتدور عليه؟</h3>
  <p>قولنا إيه الملف اللي محتاجه ونحاول نعمله لك، أو ندلّك على البديل.</p>
  <a href="{churl}" rel="noopener">{icon}<span>كلّمنا على {ch}</span></a>
</div>""".format(churl=CH_URL, ch=CH_NAME, icon=ICONS[CH_ICON])


def pay_block():
    return """<div class="pay">
  <div>
    <div class="lab">حوّل على فودافون كاش</div>
    <div class="num" dir="ltr">{vf}</div>
  </div>
  <div class="side"><button type="button" data-copy="{vf}">انسخ الرقم</button></div>
  <div class="note">بعد التحويل ابعت صورة التحويل على {ch} مع اسم الملف اللي عايزه، وبنبعتلك الملف على نفس الشات.</div>
</div>""".format(vf=e(SHOP["vodafone"]), ch=CH_NAME)


STEPS_LABEL = "%s خطوات وبس" % ar(len(DATA["buy_steps"]))


def steps_block():
    items = []
    for i, st in enumerate(DATA["buy_steps"], 1):
        items.append(
            '<div class="step"><div class="num">%s</div><h3>%s</h3><p>%s</p></div>'
            % (ar(i), e(st["t"]), e(st["d"]))
        )
    return '<div class="steps">%s</div>' % "".join(items)


# ---------------------------------------------------------------- pages
def build_home():
    n = len(PRODUCTS)
    title = "دفتر | ملفات رقمية جاهزة للطباعة — تعليم، تنظيم، سيرة ذاتية وتصميم"
    desc = ("متجر دفتر: أوراق عمل تعليمية للأطفال، مفكرات تنظيم، قوالب سيرة ذاتية وتصميم بالعربي. "
            "ملفات PDF جاهزة للطباعة، دفع فودافون كاش، واستلام على تيليجرام.")
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "دفتر",
            "url": BASE,
            "inLanguage": "ar",
            "description": desc,
            "potentialAction": {
                "@type": "SearchAction",
                "target": {"@type": "EntryPoint", "urlTemplate": BASE + "index.html?q={search_term_string}"},
                "query-input": "required name=search_term_string",
            },
        },
        {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": "دفتر",
            "url": BASE,
            "logo": BASE + "apple-touch-icon.png",
        },
    ]
    hero_card = ""
    if PRODUCTS:
        p = PRODUCTS[0]
        hero_card = ('<a class="herocard" href="p-%s.html"><img src="%s" alt="%s" width="900" height="1125">'
                     '<span>%s</span></a>' % (p["id"], p["cover"], e(p["cover_alt"]), e(p["card_name"])))

    cards = "".join(card(p) for p in PRODUCTS) + help_card()
    html_out = head(title, desc, BASE, BASE + "og.png", ld)
    html_out += header(active="all", grid=True)
    html_out += """<section class="hero"><div class="wrap heroin">
  <div>
    <h1>ملفات رقمية جاهزة تطبعها وتستخدمها في نفس اليوم</h1>
    <p>دفتر بيجمع أوراق عمل تعليمية، مفكرات تنظيم، وقوالب شغل وتصميم بالعربي. تختار الملف، تحوّل على فودافون كاش، والملف يوصلك على {ch} جاهز للاستخدام على طول.</p>
    <div class="hero-chips"><span>ملفات PDF وWord وZIP</span><span>دفع فودافون كاش</span><span>استلام على {ch}</span></div>
  </div>
  {hero}
</div></section>

<section class="sec"><div class="wrap">
  <div class="sechead"><h2>الأقسام</h2><p>اختار القسم اللي محتاجه</p></div>
  <div class="sections">{sections}</div>
</div></section>

<section class="sec" id="products"><div class="wrap">
  <div class="sechead"><h2>المنتجات</h2><span class="count" id="count"></span></div>
  <div class="grid" id="grid" data-label="منتج">{cards}</div>
  <div class="empty" id="noresults" hidden>
    <span class="ico" aria-hidden="true">{sicon}</span>
    <h3>مفيش نتائج للبحث ده</h3>
    <p>جرّب كلمة تانية زي «تأسيس» أو «سيرة ذاتية»، أو كلّمنا وإحنا نعملك الملف اللي محتاجه.</p>
    <a class="btn btn-ghost" href="{churl}" rel="noopener">كلّمنا على {ch}</a>
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="sechead"><h2>إزاي تشتري</h2><p>{stepslabel}</p></div>
  {steps}
  {pay}
</div></section>
""".format(
        hero=hero_card,
        sections="".join(section_card(s) for s in SECTIONS),
        cards=cards,
        sicon=ICONS["search"],
        churl=CH_URL,
        ch=CH_NAME,
        steps=steps_block(), stepslabel=STEPS_LABEL,
        pay=pay_block(),
    )
    html_out += footer()
    return html_out


def build_section(s):
    prods = products_in(s["id"])
    idx = 1 + [x["id"] for x in SECTIONS].index(s["id"])
    crumb_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": s["name"],
             "item": BASE + "qism-%s.html" % s["id"]},
        ],
    }
    ld = [crumb_ld]
    if prods:
        ld.append({
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": s["name"],
            "url": BASE + "qism-%s.html" % s["id"],
            "description": s["page_desc"],
            "inLanguage": "ar",
            "mainEntity": {
                "@type": "ItemList",
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "url": BASE + "p-%s.html" % p["id"],
                     "name": p["card_name"]}
                    for i, p in enumerate(prods)
                ],
            },
        })
    robots = "index,follow" if prods else "noindex,follow"
    og = BASE + (prods[0]["cover"] if prods else "og.png")

    if prods:
        body = '<div class="grid" id="grid" data-label="منتج">%s</div>' % "".join(card(p) for p in prods)
    else:
        body = """<div class="empty">
    <span class="ico" aria-hidden="true">{icon}</span>
    <h3>القسم ده لسه بيتجهز</h3>
    <p>بنحضّر أول ملفات قسم «{name}». لو محتاج ملف معيّن في القسم ده، قولنا عليه وإحنا نعمله ونبعتهولك.</p>
    <a class="btn btn-ghost" href="{churl}" rel="noopener">كلّمنا على {ch}</a>
  </div>""".format(icon=ICONS[s["icon"]], name=e(s["name"]), ch=CH_NAME,
                   churl=tg_link())

    out = head(
        "%s | دفتر" % s["name"],
        s["page_desc"],
        BASE + "qism-%s.html" % s["id"],
        og,
        ld,
        robots=robots,
    )
    out += header(active=s["id"], grid=bool(prods))
    out += """<div class="wrap">
  <nav class="crumb" aria-label="مسار التنقل"><a href="index.html">الرئيسية</a><span class="sep">/</span><span>{name}</span></nav>
</div>
<section class="wrap schero">
  <span class="ico" aria-hidden="true">{icon}</span>
  <h1>{name}</h1>
  <p>{desc}</p>
</section>
<section class="sec" style="padding-top:0"><div class="wrap">
  <div class="sechead"><h2>ملفات القسم</h2><span class="count" id="count"></span></div>
  {body}
  <div class="empty" id="noresults" hidden>
    <span class="ico" aria-hidden="true">{sicon}</span>
    <h3>مفيش نتائج للبحث ده في القسم</h3>
    <p>جرّب كلمة تانية، أو شوف كل المنتجات في <a href="index.html" style="color:var(--teal);font-weight:800">الصفحة الرئيسية</a>.</p>
  </div>
</div></section>
<section class="sec"><div class="wrap">
  <div class="sechead"><h2>إزاي تشتري</h2><p>{stepslabel}</p></div>
  {steps}
  {pay}
</div></section>
""".format(
        name=e(s["name"]), icon=ICONS[s["icon"]], desc=e(s["desc"]), body=body,
        sicon=ICONS["search"], steps=steps_block(), stepslabel=STEPS_LABEL, pay=pay_block(),
    )
    out += footer()
    return out


def build_product(p):
    s = section_of(p["section"])
    images = [p["cover"]] + [x["src"] for x in p["samples"]]
    thumbs = []
    for i, img in enumerate(images):
        alt = p["cover_alt"] if i == 0 else p["samples"][i - 1]["alt"]
        thumbs.append(
            '<button type="button" class="%s" aria-label="%s"><img src="%s" alt="%s" data-full="%s" loading="lazy"></button>'
            % ("on" if i == 0 else "", e(alt), img, e(alt), img)
        )
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": p["card_name"],
            "image": [BASE + i for i in images],
            "description": p["page_desc"],
            "brand": {"@type": "Brand", "name": "دفتر"},
            "category": s["name"],
            "offers": {
                "@type": "Offer",
                "url": BASE + "p-%s.html" % p["id"],
                "price": str(p["price"]),
                "priceCurrency": "EGP",
                "availability": "https://schema.org/InStock",
                "itemCondition": "https://schema.org/NewCondition",
                "seller": {"@type": "Organization", "name": "دفتر"},
            },
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": BASE},
                {"@type": "ListItem", "position": 2, "name": s["name"], "item": BASE + "qism-%s.html" % s["id"]},
                {"@type": "ListItem", "position": 3, "name": p["card_name"],
                 "item": BASE + "p-%s.html" % p["id"]},
            ],
        },
    ]
    bullets = "".join("<li>%s<span>%s</span></li>" % (ICONS["check"], e(b)) for b in p["bullets"])
    contents = "".join("<li>%s<span>%s</span></li>" % (ICONS["check"], e(c)) for c in p["contents"])
    faq = "".join(
        "<details><summary>%s</summary><p>%s</p></details>" % (e(f["q"]), e(f["a"])) for f in p["faq"]
    )
    out = head(p["page_title"], p["page_desc"], BASE + "p-%s.html" % p["id"], BASE + p["cover"], ld)
    out += header(active=s["id"], grid=False)
    out += """<div class="wrap">
  <nav class="crumb" aria-label="مسار التنقل"><a href="index.html">الرئيسية</a><span class="sep">/</span><a href="qism-{sid}.html">{sname}</a><span class="sep">/</span><span>{name}</span></nav>
</div>
<div class="wrap pdp">
  <div class="gallery" data-gallery>
    <div class="mainimg"><img id="mainimg" src="{cover}" alt="{calta}" width="900" height="1260"></div>
    <div class="thumbs">{thumbs}</div>
  </div>
  <div class="pdpinfo">
    <h1>{name}</h1>
    <div class="tags">{tags}</div>
    <p class="lead">{lead}</p>
    <div class="pricebox"><span class="price">{price}</span><span class="pn">دفعة واحدة · مفيش اشتراك</span></div>
    {order}
    <ul class="facts">
      <li>{check}<span>الاستلام على {ch} بعد التحويل، غالبًا في نفس اليوم.</span></li>
      <li>{check}<span>{files_note}</span></li>
      <li>{check}<span>الدفع فودافون كاش على <span dir="ltr">{vf}</span>.</span></li>
    </ul>
    <p class="small">منتج رقمي: بيتسلّم بعد الدفع، ومفيش استرجاع بعد ما يتبعت. لو فيه مشكلة في الملف نفسه، بنصلّحها أو نرجّع المبلغ. تفاصيل الاستخدام في <a href="shurut.html" style="color:var(--teal);font-weight:700">الشروط</a>.</p>
  </div>
</div>

<section class="sec"><div class="wrap">
  <div class="sechead"><h2>إيه اللي جوه الملف</h2><p>{npages}</p></div>
  <ul class="contents">{contents}</ul>
</div></section>

<section class="sec"><div class="wrap">
  <h2 style="font-size:18px;margin-bottom:10px">الملف ده لمين</h2>
  <div class="prose"><p>{forwho}</p></div>
  <h2 style="font-size:18px;margin:18px 0 10px">اللي بيميزه</h2>
  <ul class="facts">{bullets}</ul>
</div></section>

<section class="sec"><div class="wrap">
  <h2 style="font-size:18px;margin-bottom:10px">أسئلة بتتكرر</h2>
  {faq}
</div></section>

<section class="sec"><div class="wrap">
  <div class="sechead"><h2>إزاي تشتري</h2><p>{stepslabel}</p></div>
  {steps}
  {pay}
</div></section>
""".format(
        sid=s["id"], sname=e(s["name"]), name=e(p["card_name"]), cover=p["cover"],
        calta=e(p["cover_alt"]), thumbs="".join(thumbs), format=e(p["format"]),
        tags="".join('<span class="tag">%s</span>' % e(t)
                    for t in [p["format"]] + list(p.get("tags", [])) + [s["name"]]),
        files_note=e(p.get("files_note", "ملف PDF جاهز للطباعة على A4، من غير برامج.")),
        lead=e(p["lead"]), price=money(p["price"]), order=order_buttons(p),
        ch=CH_NAME, check=ICONS["check"], vf=e(SHOP["vodafone"]),
        npages=e(p["format"]), contents=contents, forwho=e(p["for"]),
        bullets=bullets, faq=faq, steps=steps_block(), stepslabel=STEPS_LABEL, pay=pay_block(),
    )
    out += footer()
    return out


def build_terms():
    title = "الشروط والأحكام | دفتر"
    desc = ("شروط شراء الملفات الرقمية من دفتر: الدفع فودافون كاش، التسليم على تيليجرام، "
            "مفيش استرجاع بعد ما يتبعت، ولو فيه مشكلة في الملف بنصلّحها أو نرجّع المبلغ.")
    ld = [{
        "@context": "https://schema.org", "@type": "WebPage",
        "name": "الشروط والأحكام", "url": BASE + "shurut.html", "inLanguage": "ar",
    }]
    out = head(title, desc, BASE + "shurut.html", BASE + "og.png", ld)
    out += header(active=None, grid=False)
    out += """<div class="wrap">
  <nav class="crumb" aria-label="مسار التنقل"><a href="index.html">الرئيسية</a><span class="sep">/</span><span>الشروط والأحكام</span></nav>
</div>
<section class="wrap schero">
  <h1>الشروط والأحكام</h1>
  <p>مكتوبة ببساطة عشان تعرف بالظبط بتشتري إيه وبتستلمه إزاي. آخر تحديث: {date}.</p>
</section>
<section class="sec" style="padding-top:0"><div class="wrap prose">
  <h3>١) المنتج رقمي</h3>
  <p>كل الملفات المعروضة في دفتر ملفات رقمية بصيغ مختلفة (PDF أو Word أو ZIP حسب المنتج)، جاهزة للاستخدام على الموبايل والكمبيوتر، والملفات اللي مخصصة للطباعة مكتوب عليها كده. مش بيتبعت أي منتج ورقي بالبريد.</p>

  <h3>٢) الدفع</h3>
  <p>الدفع فودافون كاش على الرقم <span dir="ltr">{vf}</span> فقط. مفيش دفع عند الاستلام، ومفيش بوابات دفع على الموقع. لو حد طلب منك التحويل على رقم تاني، مش إحنا.</p>

  <h3>٣) التسليم</h3>
  <p>بعد التحويل، ابعت صورة التحويل على {ch} مع اسم الملف. بنبعت الملف على نفس الشات، غالبًا في نفس اليوم. لو حصل تأخير، كلّمنا على تيليجرام.</p>

  <h3>٤) الاسترجاع</h3>
  <p>الملف رقمي، ومفيش استرجاع بعد ما يتبعت. لو فيه مشكلة في الملف نفسه، بنصلّحها أو نرجّع المبلغ.</p>

  <h3>٥) الاستخدام والترخيص</h3>
  <p>الملفات للاستخدام الشخصي، وممنوع إعادة بيعها أو توزيعها، أو رفعها على أي موقع أو جروب، أو استخدامها في منتج تاني بيتباع.</p>
  <p>الترخيص حسب المنتج:</p>
  <ul>
    <li>ورق تأسيس عربي: لطفل واحد في البيت، أو لفصل واحد لو أنت مدرّس.</li>
    <li>مفكرة تنظيم: للاستخدام الشخصي، وتقدر تطبعها لنفسك كتر ما تحتاج.</li>
    <li>حزمة سيرة ذاتية: للاستخدام الشخصي في التقديم على الوظائف، من غير حد على عدد المرات.</li>
    <li>حزمة محتوى ٣٠ يوم: للنشر على حساب مشروعك، من غير إعادة بيع التصميمات نفسها أو توزيعها كملفات.</li>
  </ul>

  <h3>٦) الأسعار</h3>
  <p>الأسعار بالجنيه المصري ومكتوبة على صفحة كل منتج. بنقدر نغيّر السعر في أي وقت، والسعر اللي بتحوّل عليه هو اللي بيمشي.</p>

  <h3>٧) التواصل</h3>
  <p>أي سؤال قبل أو بعد الشراء: {ch} <a href="{churl}" rel="noopener" style="color:var(--teal);font-weight:800">من هنا</a>.</p>
</div></section>
""".format(vf=e(SHOP["vodafone"]), ch=CH_NAME, churl=CH_URL, date="١٢ ديسمبر ٢٠٢٦")
    out += footer()
    return out


def build_404():
    out = head("الصفحة مش موجودة | دفتر", "الصفحة اللي بتدور عليها مش موجودة في دفتر.",
               BASE + "404.html", BASE + "og.png", robots="noindex,follow")
    out += header(active=None, grid=False)
    out += """<section class="wrap schero" style="padding:40px 14px">
  <h1>الصفحة دي مش موجودة</h1>
  <p>يمكن اللينك قديم أو فيه غلطة. ارجع للصفحة الرئيسية أو شوف الأقسام من فوق.</p>
  <p style="margin-top:14px"><a class="btn btn-ghost" href="index.html">الرجوع للرئيسية</a></p>
</section>
"""
    out += footer()
    return out


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


def prep_image(src_name, out_name, width, quality=86):
    src = os.path.join(DOWN, src_name)
    im = Image.open(src).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(os.path.join(OUT, out_name), "JPEG", quality=quality, optimize=True, progressive=True)


def make_icon():
    navy = (27, 42, 74, 255)
    cream = (253, 248, 240, 255)
    im = Image.new("RGBA", (180, 180), navy)
    d = ImageDraw.Draw(im)
    font = None
    for path in ("/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
                 "/usr/share/fonts/truetype/noto/NotoSansArabic-SemiBold.ttf"):
        if os.path.exists(path):
            font = ImageFont.truetype(path, 118)
            break
    if font is None:
        import subprocess
        out = subprocess.run(["fc-match", "-f", "%{file}", "Noto Sans Arabic:bold"],
                             capture_output=True, text=True).stdout.strip()
        font = ImageFont.truetype(out, 118)
    d.text((90, 96), "د", font=font, fill=cream, anchor="mm")
    im.convert("RGB").save(os.path.join(OUT, "apple-touch-icon.png"), "PNG", optimize=True)


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="دفتر">
<rect width="64" height="64" rx="15" fill="#1b2a4a"/>
<rect x="13" y="13" width="38" height="38" rx="8" fill="#fdf8f0" opacity=".08"/>
<text x="32" y="46" text-anchor="middle" font-family="Noto Sans Arabic,Cairo,Tahoma,sans-serif" font-size="34" font-weight="700" fill="#fdf8f0">د</text>
</svg>
"""


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    write("index.html", build_home())
    for s in SECTIONS:
        write("qism-%s.html" % s["id"], build_section(s))
    for p in PRODUCTS:
        write("p-%s.html" % p["id"], build_product(p))
    write("shurut.html", build_terms())
    write("404.html", build_404())

    shutil.copy(os.path.join(ROOT, "style.css"), os.path.join(OUT, "style.css"))
    shutil.copy(os.path.join(ROOT, "app.js"), os.path.join(OUT, "app.js"))
    write("favicon.svg", FAVICON)
    make_icon()

    for p in PRODUCTS:
        prep_image(p["cover_src"], p["cover"], 900)
        for s in p["samples"]:
            prep_image(s["origin"], s["src"], 900)

    if SHOP.get("gsc_html_file"):
        write(SHOP["gsc_html_file"], "google-site-verification: %s\n" % SHOP["gsc_html_file"])

    # A snapshot of the source, kept in the repo so the site can be rebuilt later.
    # The leading underscore keeps the folder out of the published Pages output,
    # and robots.txt disallows it in case that ever changes.
    src = os.path.join(OUT, "_src")
    os.makedirs(src, exist_ok=True)
    for name in ("build.py", "content.json", "style.css", "app.js", "links.json", "NOTES.md"):
        path = os.path.join(ROOT, name)
        if os.path.exists(path):
            shutil.copy(path, os.path.join(src, name))

    og = os.path.join(ASSETS, "og.png")
    if os.path.exists(og):
        shutil.copy(og, os.path.join(OUT, "og.png"))

    pages = ["index.html"]
    for s in SECTIONS:
        if products_in(s["id"]):
            pages.append("qism-%s.html" % s["id"])
    pages += ["p-%s.html" % p["id"] for p in PRODUCTS]
    pages.append("shurut.html")
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for pg in pages:
        loc = BASE if pg == "index.html" else BASE + pg
        pri = "1.0" if pg == "index.html" else ("0.8" if pg.startswith("p-") else "0.7")
        sm.append("  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>" % (loc, TODAY, pri))
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm) + "\n")
    write("robots.txt", "User-agent: *\nAllow: /\nDisallow: /_src/\n\nSitemap: %ssitemap.xml\n" % BASE)

    print("built %d files into %s" % (len(os.listdir(OUT)), OUT))
    for f in sorted(os.listdir(OUT)):
        print("  %-32s %6.1f KB" % (f, os.path.getsize(os.path.join(OUT, f)) / 1024))


if __name__ == "__main__":
    main()
