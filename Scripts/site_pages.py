#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
site_pages.py — الصفحات الداخلية للموقع + الهيدر والفوتر المشتركين.
====================================================================

ده الجزء اللي بيحوّل الموقع من صفحة واحدة لموقع كامل ٥ صفحات:

    index.html    الرئيسية      (من قالب index.html زي ما هو)
    about.html    من نحن
    services.html خدماتنا
    work.html     أعمالنا
    contact.html  تواصل معانا

بيتستخدم من Scripts/make_site.py — مش بيتشغّل لوحده.
"""

import html as _html
from urllib.parse import quote


# ------------------------------------------------------------------ أدوات
def e(value):
    """تهريب النص عشان يتحط في HTML بأمان."""
    return _html.escape("" if value is None else str(value), quote=True)


def nav_html(items, active):
    out = []
    for href, label in items:
        cls = ' class="active" aria-current="page"' if href == active else ""
        out.append('<a href="%s"%s>%s</a>' % (e(href), cls, e(label)))
    return "\n".join(out)


def wa_button(v, label="واتساب", cls="btn btn-ghost"):
    if not v.get("wa_link"):
        return ""
    return (
        '<a class="%s" href="%s" target="_blank" rel="noopener">%s</a>'
        % (cls, e(v["wa_link"]), e(label))
    )


def call_button(v, label="اتصل بينا", cls="btn btn-primary"):
    if not v.get("call_link"):
        return ""
    return '<a class="%s" href="%s">%s</a>' % (cls, e(v["call_link"]), e(label))


# ------------------------------------------------------------------ الهيدر والفوتر
def header_html(v, active):
    tagline = v.get("tagline") or ""
    small = '<small>%s</small>' % e(tagline) if tagline else ""
    call = ""
    if v.get("call_link"):
        call = (
            '<a class="header-call" href="%s">'
            '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<path d="M6.6 3.5h3l1.4 3.6-1.9 1.5a11 11 0 0 0 5.3 5.3l1.5-1.9 3.6 1.4v3a2 2 0 0 1-2.2 2'
            'A16.5 16.5 0 0 1 4.6 5.7a2 2 0 0 1 2-2.2z"/></svg>'
            '<span dir="ltr">%s</span></a>' % (e(v["call_link"]), e(v.get("phone_display_first") or ""))
        )
    return """
<header class="site-header" id="top">
  <div class="wrap header-inner">
    <a class="brand" href="index.html" aria-label="{name} - الصفحة الرئيسية">
      <span class="brand-mark" aria-hidden="true">{logo}</span>
      <span class="brand-text">
        <strong>{name}</strong>
        {small}
      </span>
    </a>

    <nav class="nav" id="nav" aria-label="القائمة الرئيسية">
{nav}
    </nav>
    {call}

    <button class="nav-toggle" id="navToggle" aria-expanded="false" aria-controls="nav" aria-label="فتح القائمة">
      <span></span><span></span><span></span>
    </button>
  </div>
</header>
""".format(
        name=e(v["name"]),
        logo=v.get("logo_html") or "",
        small=small,
        nav=nav_html(v["pages_nav"], active),
        call=call,
    )


def footer_html(v):
    phones = "\n".join(
        '<a href="%s" dir="ltr">%s</a>' % (e(p["href"]), e(p["display"])) for p in v.get("phones") or []
    )
    fb = (
        '<a href="%s" target="_blank" rel="noopener">فيسبوك</a>' % e(v["facebook"])
        if v.get("facebook")
        else ""
    )
    note = v.get("footer_note") or ""
    return """
<footer class="site-footer">
  <div class="wrap footer-inner">
    <div class="footer-brand">
      <strong>{name}</strong>
      {note}
    </div>
    <div class="footer-links">
{phones}
      {fb}
    </div>
  </div>
  <div class="wrap footer-bottom">
    <span>جميع الحقوق محفوظة لـ{name} — <span id="year">{year}</span></span>
  </div>
</footer>
""".format(
        name=e(v["name"]),
        note='<span>%s</span>' % e(note) if note else "",
        phones=phones,
        fb=fb,
        year=e(v.get("year") or ""),
    )


def mobile_bar_html(v):
    items = []
    if v.get("call_link"):
        items.append(
            '<a href="%s"><svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<path d="M6.6 3.5h3l1.4 3.6-1.9 1.5a11 11 0 0 0 5.3 5.3l1.5-1.9 3.6 1.4v3a2 2 0 0 1-2.2 2'
            'A16.5 16.5 0 0 1 4.6 5.7a2 2 0 0 1 2-2.2z"/></svg>اتصل</a>' % e(v["call_link"])
        )
    if v.get("wa_link"):
        items.append(
            '<a class="wa" href="%s" target="_blank" rel="noopener">'
            '<svg viewBox="0 0 24 24" width="17" height="17" fill="currentColor" aria-hidden="true">'
            '<path d="M12.04 2C6.6 2 2.2 6.4 2.2 11.85c0 1.74.45 3.44 1.32 4.94L2 22l5.35-1.4a9.8 9.8 0 0 0 '
            '4.69 1.2h.01c5.43 0 9.84-4.4 9.84-9.85C21.89 6.4 17.47 2 12.04 2z"/></svg>واتساب</a>'
            % e(v["wa_link"])
        )
    if not items:
        return ""
    return '<div class="mobile-bar">\n%s\n</div>' % "\n".join(items)


def document(v, active, title, description, body):
    """الغلاف الكامل لأي صفحة داخلية."""
    canonical = ""
    if v.get("site_url"):
        canonical = '<link rel="canonical" href="%s%s">' % (e(v["site_url"]), e(active))
    og_url = ""
    if v.get("site_url"):
        og_url = '<meta property="og:url" content="%s%s">' % (e(v["site_url"]), e(active))
    return """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="WXWII9SyDmNm8Wwom8f-HSnII8UkR3klLA0ZXPiZQ68">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="{theme}">
{canonical}

<meta property="og:type" content="website">
<meta property="og:site_name" content="{name}">
<meta property="og:locale" content="ar_EG">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
{og_url}

<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">

<script type="application/ld+json">
{schema}
</script>
{favicon}
<link rel="stylesheet" href="styles.css">
<style>
{theme_css}
</style>
</head>
<body>

<a class="skip" href="#main">تخطي للمحتوى</a>

{header}

<main id="main">
{body}
</main>

{footer}
{mobile}
<script src="script.js"></script>
</body>
</html>
""".format(
        title=e(title),
        desc=e(description),
        theme=e(v.get("brand_primary") or "#0B2338"),
        canonical=canonical,
        og_url=og_url,
        name=e(v["name"]),
        schema=v.get("schema_json") or "{}",
        favicon=v.get("favicon_html") or "",
        theme_css=v.get("theme_css") or "",
        header=header_html(v, active),
        body=body,
        footer=footer_html(v),
        mobile=mobile_bar_html(v),
    )


# ------------------------------------------------------------------ أجزاء مشتركة
def page_head(kicker, title, sub):
    sub_html = '<p class="page-sub">%s</p>' % e(sub) if sub else ""
    return """
  <section class="page-head">
    <div class="wrap">
      <p class="kicker light">{kicker}</p>
      <h1>{title}</h1>
      {sub}
    </div>
  </section>
""".format(kicker=e(kicker), title=e(title), sub=sub_html)


def cta_band(v):
    cta = v.get("cta") or {}
    title = cta.get("title") or ("عايز تبدأ مع %s؟" % v["name"])
    text = cta.get("text") or ""
    buttons = call_button(v, "اتصل بينا") + " " + wa_button(v, cta.get("button") or "كلمنا على واتساب")
    if not buttons.strip():
        return ""
    text_html = "<p>%s</p>" % e(text) if text else ""
    return """
  <section class="section section-tight">
    <div class="wrap">
      <div class="cta-band">
        <div class="cta-band-copy">
          <h2>{title}</h2>
          {text}
        </div>
        <div class="cta-band-actions">{buttons}</div>
      </div>
    </div>
  </section>
""".format(title=e(title), text=text_html, buttons=buttons)


def service_card(icon_svg, service):
    points = [str(p).strip() for p in (service.get("points") or []) if str(p).strip()]
    points_html = ""
    if points:
        points_html = '<ul class="points">%s</ul>' % "".join("<li>%s</li>" % e(p) for p in points)
    return """
        <article class="card">
          <span class="card-icon" aria-hidden="true">{icon}</span>
          <h3>{title}</h3>
          <p>{text}</p>
          {points}
        </article>
""".format(
        icon=icon_svg(service.get("icon")),
        title=e(service.get("title")),
        text=e(service.get("text") or service.get("description") or ""),
        points=points_html,
    )


def gallery_items_html(v):
    out = []
    for shot in v.get("gallery") or []:
        alt = shot.get("alt") or ("%s — صورة من أعمالنا" % v["name"])
        out.append(
            """
        <figure class="shot">
          <img src="%s" alt="%s" loading="lazy" onerror="this.closest('figure').classList.add('missing')">
          <figcaption class="shot-fallback">
            <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.6"
                 stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18"
                 height="14" rx="2.5"/><circle cx="8.5" cy="10" r="1.6"/><path d="M21 16l-5-4.5L7 19"/></svg>
            <span>صورة من شغلنا</span>
          </figcaption>
        </figure>
"""
            % (e(shot["src"]), e(alt))
        )
    return "".join(out)


def hours_html(v):
    hours = v.get("hours") or []
    if not hours:
        return ""
    rows = "".join(
        "<li><span>%s</span><strong>%s</strong></li>" % (e(h.get("day")), e(h.get("time") or "—"))
        for h in hours
    )
    return '<ul class="hours">%s</ul>' % rows


def contact_rows(v):
    rows = []
    for phone in v.get("phones") or []:
        rows.append(
            '<li><span class="contact-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="19" height="19" '
            'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M6.6 3.5h3l1.4 3.6-1.9 1.5a11 11 0 0 0 5.3 5.3l1.5-1.9 3.6 1.4v3a2 2 0 0 1-2.2 2'
            'A16.5 16.5 0 0 1 4.6 5.7a2 2 0 0 1 2-2.2z"/></svg></span>'
            '<a href="%s" dir="ltr">%s</a></li>' % (e(phone["href"]), e(phone["display"]))
        )
    if v.get("email"):
        rows.append(
            '<li><span class="contact-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="19" height="19" '
            'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3.5 6.5L12 13l8.5-6.5"/></svg></span>'
            '<a href="mailto:%s" dir="ltr">%s</a></li>' % (e(v["email"]), e(v["email"]))
        )
    return '<ul class="contact-list">%s</ul>' % "".join(rows) if rows else ""


# ------------------------------------------------------------------ الصفحات
def page_about(v):
    about = v.get("about") or {}
    title = about.get("title") or ("عن %s" % v["name"])
    paragraphs = [str(p).strip() for p in (about.get("paragraphs") or []) if str(p).strip()]
    if not paragraphs:
        paragraphs = [p for p in [v.get("description")] if p]

    story = "".join("<p>%s</p>" % e(p) for p in paragraphs)
    highlights = ""
    if v.get("why"):
        cards = "".join(
            '<div class="why-item"><span class="why-num">%02d</span><h3>%s</h3><p>%s</p></div>'
            % (index, e(item.get("title")), e(item.get("text") or ""))
            for index, item in enumerate(v["why"], start=1)
        )
        highlights = """
      <div class="about-highlights">
        <h2>%s</h2>
        <div class="why-grid">%s</div>
      </div>
""" % (e(v.get("labels", {}).get("why") or "ليه إحنا"), cards)

    quick = []
    quick.append("<li><span>الاسم</span><strong>%s</strong></li>" % e(v["name"]))
    if v.get("areas"):
        quick.append("<li><span>بنشتغل في</span><strong>%s</strong></li>" % e(" · ".join(v["areas"])))
    if v.get("address"):
        quick.append("<li><span>العنوان</span><strong>%s</strong></li>" % e(v["address"]))
    if v.get("phones"):
        quick.append(
            '<li><span>التليفون</span><strong dir="ltr">%s</strong></li>' % e(v["phones"][0]["display"])
        )
    quick_html = '<ul class="mini-list">%s</ul>' % "".join(quick)

    body = page_head("عن الشركة", title, v.get("tagline") or "") + """
  <section class="section">
    <div class="wrap">
      <div class="split">
        <div class="prose">
{story}
        </div>
        <aside class="side-card">
          <h3>باختصار</h3>
          {quick}
          {hours}
          <div class="side-actions">{call}{wa}</div>
        </aside>
      </div>
{highlights}
    </div>
  </section>
""".format(
        story=story,
        quick=quick_html,
        hours=hours_html(v),
        call=call_button(v, "اتصل بينا"),
        wa=wa_button(v, "واتساب"),
        highlights=highlights,
    ) + cta_band(v)
    return title, (v.get("description") or v.get("tagline") or v["name"]), body


def page_services(v):
    services = v.get("services") or []
    cards = "".join(service_card(v["icon_svg"], s) for s in services)
    sub = (v.get("headings") or {}).get("services_sub") or v.get("description") or ""
    title = (v.get("headings") or {}).get("services") or "خدماتنا"
    body = page_head("خدماتنا", title, sub) + """
  <section class="section">
    <div class="wrap">
      <div class="cards cards-3">
{cards}
      </div>
    </div>
  </section>
""".format(cards=cards) + cta_band(v)
    return title, (v.get("description") or v["name"]), body


def page_work(v):
    title = (v.get("headings") or {}).get("work") or "أعمالنا"
    sub = (v.get("headings") or {}).get("work_sub") or ""
    note = (v.get("labels") or {}).get("work_note") or "دي صور من شغلنا الحقيقي — كل صورة لشغل اتعمل بمعاييرنا."
    body = page_head("أعمالنا", title, sub) + """
  <section class="section">
    <div class="wrap">
      <div class="gallery gallery-wide">
{gallery}
      </div>
      <p class="work-note">{note}</p>
    </div>
  </section>
""".format(gallery=gallery_items_html(v), note=e(note)) + cta_band(v)
    return title, (v.get("description") or v["name"]), body


def page_contact(v):
    title = (v.get("labels") or {}).get("contact") or "تواصل معانا"
    sub = (v.get("cta") or {}).get("text") or v.get("tagline") or ""
    map_html = ""
    if v.get("map_query"):
        map_html = (
            '<div class="map-embed"><iframe src="https://maps.google.com/maps?q=%s&output=embed" '
            'loading="lazy" title="موقعنا على الخريطة"></iframe></div>' % e(quote(str(v["map_query"])))
        )

    form_html = ""
    if v.get("wa_number"):
        form_html = """
        <form class="form-card" id="waForm">
          <h3>ابعتلنا رسالة على واتساب</h3>
          <div class="field">
            <label for="waName">اسمك</label>
            <input id="waName" name="name" autocomplete="name" required>
          </div>
          <div class="field">
            <label for="waPhone">رقمك (اختياري)</label>
            <input id="waPhone" name="phone" inputmode="tel" autocomplete="tel">
          </div>
          <div class="field">
            <label for="waMsg">عايز إيه؟</label>
            <textarea id="waMsg" name="message" rows="3" required></textarea>
          </div>
          <button class="btn btn-primary" type="submit">ابعت على واتساب</button>
          <p class="form-note">الرسالة بتفتح على واتساب جاهزة — مش محتاج تسجّل أي حاجة عندنا.</p>
        </form>
        <script>
        (function () {{
          var form = document.getElementById('waForm');
          if (!form) return;
          form.addEventListener('submit', function (ev) {{
            ev.preventDefault();
            var name = (document.getElementById('waName').value || '').trim();
            var phone = (document.getElementById('waPhone').value || '').trim();
            var msg = (document.getElementById('waMsg').value || '').trim();
            var text = 'السلام عليكم، أنا ' + name + (phone ? ' — رقمي: ' + phone : '') + '\\n' + msg;
            window.open('https://wa.me/{number}?text=' + encodeURIComponent(text), '_blank');
          }});
        }})();
        </script>
""".format(number=e(v["wa_number"]))

    address_html = ""
    if v.get("address"):
        address_html = '<p class="contact-line"><strong>العنوان:</strong> %s</p>' % e(v["address"])

    note_html = ""
    if v.get("contact_note"):
        note_html = '<p class="contact-person">%s</p>' % e(v["contact_note"])

    hours_block = hours_html(v)
    hours_section = ""
    if hours_block:
        hours_section = '<div class="side-card hours-card"><h3>مواعيد الشغل</h3>%s</div>' % hours_block

    body = page_head("تواصل", title, sub) + """
  <section class="section section-contact">
    <div class="wrap contact-inner">
      <div class="contact-copy">
        <p class="kicker light">كلمنا في أي وقت</p>
        <h2>قوللنا محتاج إيه</h2>
{rows}
{note}
        <div class="hero-actions">{call}{wa}</div>
        {address}
      </div>
      <div class="contact-side">
        {form}
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="split">
        <div class="prose">
          <h2>إحنا فين؟</h2>
          <p>{areas_text}</p>
          {map}
        </div>
        {hours_section}
      </div>
    </div>
  </section>
""".format(
        title=e(title),
        rows=contact_rows(v),
        note=note_html,
        call=call_button(v, "اتصل بينا"),
        wa=wa_button(v, "كلمنا على واتساب"),
        address=address_html,
        form=form_html,
        areas_text=e(("بنشتغل في: " + " · ".join(v["areas"])) if v.get("areas") else ""),
        map=map_html,
        hours_section=hours_section,
    ) + cta_band(v)
    return title, (v.get("description") or v["name"]), body


# ------------------------------------------------------------------ التجميع
def build_all(v):
    """يرجّع قائمة الصفحات: [(اسم الملف, العنوان, الوصف, HTML)]"""
    pages = []
    v.setdefault("labels", {})
    v.setdefault("headings", {})

    about_title, about_desc, about_body = page_about(v)
    pages.append(
        ("about.html", "%s | %s" % (about_title, v["name"]), about_desc, document(v, "about.html", "%s | %s" % (about_title, v["name"]), about_desc, about_body))
    )

    if v.get("services"):
        s_title, s_desc, s_body = page_services(v)
        pages.append(
            ("services.html", "%s | %s" % (s_title, v["name"]), s_desc, document(v, "services.html", "%s | %s" % (s_title, v["name"]), s_desc, s_body))
        )

    if v.get("gallery"):
        w_title, w_desc, w_body = page_work(v)
        pages.append(
            ("work.html", "%s | %s" % (w_title, v["name"]), w_desc, document(v, "work.html", "%s | %s" % (w_title, v["name"]), w_desc, w_body))
        )

    c_title, c_desc, c_body = page_contact(v)
    pages.append(
        ("contact.html", "%s | %s" % (c_title, v["name"]), c_desc, document(v, "contact.html", "%s | %s" % (c_title, v["name"]), c_desc, c_body))
    )

    return pages


def dashboard(clients, base_url, title="مواقع العملاء"):
    """صفحة البداية اللي بتعرض كل المواقع اللي اتبنت."""
    cards = []
    for item in clients:
        cards.append(
            """
      <a class="dash-card" href="{slug}/index.html">
        <strong>{name}</strong>
        <span>{slug}</span>
      </a>""".format(name=e(item.get("name") or item["slug"]), slug=e(item["slug"]))
        )
    if not cards:
        cards.append(
            '<p class="dash-empty">مفيش مواقع لسه. زوّد ملف عميل في مجلد <code>clients</code> وهيبني لوحده.</p>'
        )
    return """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="WXWII9SyDmNm8Wwom8f-HSnII8UkR3klLA0ZXPiZQ68">
<title>{title}</title>
<meta name="robots" content="noindex">
<style>
  :root{{--navy:#0B2338;--gold:#E4A11B;--line:#E2E8EE;--muted:#5C7186}}
  *{{box-sizing:border-box}}
  body{{margin:0;font-family:'Segoe UI',Tahoma,Arial,sans-serif;background:#F7F3EA;color:var(--navy);
        line-height:1.8;padding:26px 18px 60px}}
  .wrap{{max-width:760px;margin:0 auto}}
  h1{{font-size:24px;margin:0 0 6px}}
  p.lead{{color:var(--muted);margin:0 0 24px;font-size:15px}}
  .grid{{display:grid;gap:12px}}
  .dash-card{{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);
        border-radius:14px;padding:16px 18px;text-decoration:none;color:inherit;box-shadow:0 2px 10px rgba(11,35,56,.05)}}
  .dash-card strong{{font-size:16.5px}}
  .dash-card span{{color:var(--muted);font-size:13px;direction:ltr;text-align:right}}
  .dash-card:hover{{border-color:var(--gold)}}
  .dash-empty{{color:var(--muted);font-size:14.5px}}
  .builder{{display:inline-block;margin-top:26px;background:var(--navy);color:#fff;text-decoration:none;
        padding:12px 20px;border-radius:12px;font-weight:700}}
  .builder:hover{{background:#123A5A}}
  code{{background:#fff;border:1px solid var(--line);border-radius:6px;padding:1px 6px;font-size:13px}}
</style>
</head>
<body>
  <div class="wrap">
    <h1>{title}</h1>
    <p class="lead">كل موقع هنا اتبنى لوحده من ملف بيانات العميل. دوس على أي اسم تشوف الموقع.</p>
    <div class="grid">{cards}</div>
    <a class="builder" href="builder/index.html">برنامج عمل موقع جديد</a>
  </div>
</body>
</html>
""".format(title=e(title), cards="".join(cards))
