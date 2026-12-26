#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مولّد مواقع العملاء — أمر واحد يطلع موقع كامل جاهز للنشر.

    python3 Scripts/make_site.py clients/example.json
    python3 Scripts/make_site.py clients/example.json --out dist/example

مفيش أي مكتبة خارجية: Python 3 القياسي بس.
لو خانة فاضية في ملف العميل، القسم بتاعها بيتشال من الموقع خالص —
مفيش أي نص بديل أو صورة وهمية.
"""

import html
import json
import os
import re
import shutil
import sys
from datetime import date

import site_pages

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TPL_DIR = os.path.join(HERE, "site_template")
FONT_DIR = os.path.join(REPO, "assets", "fonts")

DEFAULT_BRAND = {"primary": "#0B2338", "accent": "#E4A11B"}

# ---------------------------------------------------------------- الأيقونات
# كل أيقونة عبارة عن مسارات SVG. في ملف العميل بتكتب اسم الأيقونة بس،
# مثال: "icon": "shield" — ولو الاسم مش موجود بنستخدم علامة صح.
ICONS = {
    "check": '<path d="M4 12.5l5 5 11-11"/>',
    "shield": '<path d="M12 3l7 3v5.2c0 4.4-2.9 7.6-7 9.3-4.1-1.7-7-4.9-7-9.3V6z"/><path d="M8.6 12.1l2.3 2.3 4.4-4.6"/>',
    "drop": '<path d="M12 3.2s5.6 5.9 5.6 9.6a5.6 5.6 0 1 1-11.2 0C6.4 9.1 12 3.2 12 3.2z"/><path d="M9.4 14.6a2.6 2.6 0 0 0 2.6 2.6"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M19.1 4.9l-1.4 1.4M6.3 17.7l-1.4 1.4"/>',
    "tools": '<path d="M14.5 6.5a4 4 0 1 0 3 3L21 6l-3-3-3.5 3.5z"/><path d="M12.5 8.5L4 17v3h3l8.5-8.5"/>',
    "wrench": '<path d="M9 5.5A3.5 3.5 0 1 0 12.5 9L20 16.5 16.5 20 9 12.5A3.5 3.5 0 0 1 9 5.5z"/>',
    "paint": '<path d="M6 3h12v6H6z"/><path d="M12 9v4"/><path d="M9 13h6v8H9z"/>',
    "megaphone": '<path d="M3 11v2l13 6V5L3 11z"/><path d="M6 13.5V18a2 2 0 0 0 2 2h1"/><path d="M19 9a4 4 0 0 1 0 6"/>',
    "chart": '<path d="M4 20V11M10 20V4M16 20v-6"/><path d="M2 20h20"/>',
    "phone": '<path d="M6.6 3.5h3l1.4 3.6-1.9 1.5a11 11 0 0 0 5.3 5.3l1.5-1.9 3.6 1.4v3a2 2 0 0 1-2.2 2A16.5 16.5 0 0 1 4.6 5.7a2 2 0 0 1 2-2.2z"/>',
    "star": '<path d="M12 3l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 18l-5.9 3 1.2-6.5L2.5 9.9 9.1 9z"/>',
    "camera": '<rect x="3" y="6" width="18" height="14" rx="3"/><circle cx="12" cy="13" r="3.4"/><path d="M8.5 6l1.2-2h4.6L15.5 6"/>',
    "code": '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4"/><path d="M13.5 5l-3 14"/>',
    "truck": '<path d="M3 7.5h10v8H3z"/><path d="M13 10h4l3 3v2.5h-7z"/><circle cx="6.5" cy="17.5" r="1.7"/><circle cx="16.5" cy="17.5" r="1.7"/>',
    "home": '<path d="M4 11l8-7 8 7"/><path d="M6.5 10v10h11V10"/><path d="M10 20v-5h4v5"/>',
    "team": '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5"/><path d="M16 8.5a3 3 0 0 1 0 5.6"/><path d="M18.5 20c0-2.4-1-4-2.6-5"/>',
    "spark": '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/>',
    "cart": '<circle cx="9" cy="19" r="1.6"/><circle cx="17" cy="19" r="1.6"/><path d="M3 4h2l2.5 10h10L20 7H6"/>',
}


def icon_svg(name):
    body = ICONS.get((name or "").strip().lower(), ICONS["check"])
    return (
        '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        + body
        + "</svg>"
    )


# ---------------------------------------------------------------- أدوات نصية
def e(value):
    """تهريب النص عشان يتحط في HTML بأمان."""
    return html.escape("" if value is None else str(value), quote=True)


def strip_json_comments(text):
    """تشيل تعليقات // من ملف JSON مع احترام النصوص (اللينكات فيها //)."""
    out = []
    in_string = False
    escaped = False
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if in_string:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] not in "\r\n":
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def load_client(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        raw = fh.read()
    cleaned = strip_json_comments(raw)
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise SystemExit(
            "ملف العميل فيه غلط في الصيغة (JSON):\n  %s\n  السطر %s، العمود %s\n"
            "أشهر سبب: فاصلة زيادة في آخر سطر، أو علامة تنصيص ناقصة."
            % (exc.msg, exc.lineno, exc.colno)
        )
    if not isinstance(data, dict):
        raise SystemExit("ملف العميل لازم يكون كائن JSON فيه خانات، مش قائمة.")
    return data


# ---------------------------------------------------------------- الألوان
def hex_to_rgb(value):
    value = (value or "").strip().lstrip("#")
    if len(value) == 3:
        value = "".join(c * 2 for c in value)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", value):
        return None
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(c)))) for c in rgb)


def mix(color, other, amount):
    """يمزج لونين: amount=0 يرجّع color، amount=1 يرجّع other."""
    return tuple(c * (1 - amount) + o * amount for c, o in zip(color, other))


def theme_css(brand):
    """يطلّع متغيرات الألوان اللي الستايل بيقرأها."""
    primary = hex_to_rgb(brand.get("primary")) or hex_to_rgb(DEFAULT_BRAND["primary"])
    accent = hex_to_rgb(brand.get("accent")) or hex_to_rgb(DEFAULT_BRAND["accent"])
    white = (255, 255, 255)
    black = (0, 0, 0)
    lines = [
        ":root{",
        "  --navy-900:%s;" % rgb_to_hex(mix(primary, black, 0.35)),
        "  --navy-800:%s;" % rgb_to_hex(primary),
        "  --navy-700:%s;" % rgb_to_hex(mix(primary, white, 0.20)),
        "  --navy-600:%s;" % rgb_to_hex(mix(primary, white, 0.34)),
        "  --gold:%s;" % rgb_to_hex(accent),
        "  --gold-dark:%s;" % rgb_to_hex(mix(accent, black, 0.18)),
        "  --sand:%s;" % rgb_to_hex(mix(accent, white, 0.93)),
        "  --ink:%s;" % rgb_to_hex(mix(primary, black, 0.10)),
        "}",
    ]
    return "\n".join(lines)


def favicon_html(brand):
    """أيقونة صغيرة في تاب المتصفح بلون الشركة (SVG مضمّن، بدون ملفات)."""
    from urllib.parse import quote

    primary = rgb_to_hex(hex_to_rgb(brand.get("primary")) or hex_to_rgb(DEFAULT_BRAND["primary"]))
    accent = rgb_to_hex(hex_to_rgb(brand.get("accent")) or hex_to_rgb(DEFAULT_BRAND["accent"]))
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>"
        "<rect width='64' height='64' rx='14' fill='%s'/>"
        "<circle cx='32' cy='32' r='13' fill='%s'/></svg>" % (primary, accent)
    )
    return '<link rel="icon" href="data:image/svg+xml,%s">' % quote(svg, safe="")


# ---------------------------------------------------------------- التليفونات
def digits_only(value):
    return re.sub(r"\D", "", str(value or ""))


def tel_href(phone, country_code):
    """يحوّل الرقم لصيغة لينك الاتصال الدولية."""
    d = digits_only(phone)
    if not d:
        return ""
    if d.startswith("00"):
        return "+" + d[2:]
    if d.startswith("0"):
        return "+" + digits_only(country_code) + d[1:]
    if str(phone).strip().startswith("+"):
        return "+" + d
    return "+" + d


def tel_link(phone, country_code):
    """لينك الاتصال الكامل اللي بيتحط في href (بيبدأ بـ tel:)."""
    href = tel_href(phone, country_code)
    return ("tel:" + href) if href else ""


def wa_href(phone, country_code):
    """يحوّل الرقم لصيغة لينك واتساب (أرقام بس، بدون +)."""
    d = digits_only(phone)
    if not d:
        return ""
    if d.startswith("00"):
        return d[2:]
    if d.startswith("0"):
        return digits_only(country_code) + d[1:]
    return d


def display_phone(phone):
    """تنسيق خفيف للرقم المصري 11 رقم؛ أي رقم تاني يظهر زي ما هو."""
    text = str(phone).strip()
    d = digits_only(text)
    if re.fullmatch(r"0\d{10}", d):
        return "%s %s %s" % (d[0:4], d[4:7], d[7:])
    return text


# ---------------------------------------------------------------- القوالب
PARTIALS_RE = re.compile(r"<!--#part\s+([a-z0-9_-]+)\s*-->(.*?)<!--#/part\s+\1\s*-->", re.S)
DIRECTIVE_RE = re.compile(r"<!--#(if|ifnot)\s+([A-Za-z0-9_]+)\s*-->|<!--#endif-->")
TOKEN_RE = re.compile(r"@@(!?)([A-Za-z0-9_]+)@@")


def read(path):
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def load_partials():
    text = read(os.path.join(TPL_DIR, "partials.html"))
    parts = {}
    for match in PARTIALS_RE.finditer(text):
        parts[match.group(1)] = match.group(2).strip()
    return parts


def render(template, ctx):
    """يستبدل الشروط والخانات في القالب (الشروط بتتقري من جوه لبرّه)."""
    root = []
    stack = []  # كل عنصر: [هيتحفظ ولا لأ، النص بتاعه]
    pos = 0
    for match in DIRECTIVE_RE.finditer(template):
        chunk = template[pos:match.start()]
        if not stack:
            root.append(chunk)
        elif stack[-1][0]:
            stack[-1][1].append(chunk)
        pos = match.end()

        kind = match.group(1)
        if kind:
            keep = bool(ctx.get(match.group(2)))
            if kind == "ifnot":
                keep = not keep
            parent_keep = stack[-1][0] if stack else True
            stack.append([keep and parent_keep, []])
        elif stack:
            keep, buf = stack.pop()
            if keep:
                (stack[-1][1] if stack else root).append("".join(buf))

    tail = template[pos:]
    if not stack:
        root.append(tail)
    elif stack[-1][0]:
        stack[-1][1].append(tail)

    def token(match):
        raw, key = match.group(1) == "!", match.group(2)
        value = ctx.get(key, "")
        if value is None:
            value = ""
        return str(value) if raw else e(value)

    return TOKEN_RE.sub(token, "".join(root))


# ---------------------------------------------------------------- الصور
def prepare_images(client, client_dir, out_dir, warn):
    """ينسخ صور العميل اللي موجودة فعلاً، ويرجّع المسارات الجاهزة."""
    assets = client.get("assets") or {}
    img_dir = os.path.join(out_dir, "assets", "img")
    copied = {}

    def copy_one(value, target_name):
        if not value:
            return ""
        source = value if os.path.isabs(value) else os.path.join(client_dir, value)
        if not os.path.isfile(source):
            warn("صورة مش موجودة واتشالت: %s" % value)
            return ""
        os.makedirs(img_dir, exist_ok=True)
        ext = os.path.splitext(source)[1].lower() or ".jpg"
        target = target_name + ext
        shutil.copyfile(source, os.path.join(img_dir, target))
        return "assets/img/" + target

    copied["logo"] = copy_one(assets.get("logo"), "logo")
    copied["hero"] = copy_one(assets.get("hero"), "hero")
    copied["og"] = copy_one(assets.get("og_image"), "og-image")

    gallery = []
    items = assets.get("gallery") or []
    for index, item in enumerate(items, start=1):
        if isinstance(item, dict):
            path = item.get("file") or ""
            alt = item.get("alt") or ""
        else:
            path = item
            alt = ""
        src = copy_one(path, "work-%d" % index)
        if src:
            gallery.append({"src": src, "alt": alt})
    copied["gallery"] = gallery
    return copied


def prepare_fonts(out_dir, warn):
    """ينسخ خط Cairo من مجلد المستودع لو موجود، ويرجّع تعريف @font-face."""
    font_dir = os.path.join(out_dir, "assets", "fonts")
    woff = ["f1.woff2", "f2.woff2", "f3.woff2"]
    if all(os.path.isfile(os.path.join(FONT_DIR, name)) for name in woff):
        os.makedirs(font_dir, exist_ok=True)
        for name in woff:
            shutil.copyfile(os.path.join(FONT_DIR, name), os.path.join(font_dir, name))
        ranges = {
            "f1.woff2": "U+0600-06FF,U+0750-077F,U+0870-0891,U+0897-08E1,U+08E3-08FF,U+200C-200E,U+2010-2011,U+204F,U+2E41,U+FB50-FDFF,U+FE70-FE74,U+FE76-FEFC",
            "f2.woff2": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD",
            "f3.woff2": "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF",
        }
        blocks = []
        for name in woff:
            blocks.append(
                "@font-face{\n"
                "  font-family:'Cairo';font-style:normal;font-weight:400 900;font-display:swap;\n"
                "  src:url('assets/fonts/%s') format('woff2');\n"
                "  unicode-range:%s;\n"
                "}" % (name, ranges[name])
            )
        return "\n".join(blocks)

    variable = "Cairo-Variable.ttf"
    if os.path.isfile(os.path.join(FONT_DIR, variable)):
        os.makedirs(font_dir, exist_ok=True)
        shutil.copyfile(os.path.join(FONT_DIR, variable), os.path.join(font_dir, variable))
        return (
            "@font-face{\n"
            "  font-family:'Cairo';font-style:normal;font-weight:200 1000;font-display:swap;\n"
            "  src:url('assets/fonts/%s') format('truetype');\n"
            "}" % variable
        )

    warn("خط Cairo مش موجود في assets/fonts — الموقع هيستخدم خط الجهاز.")
    return "/* مفيش خط محمّل: الموقع بيستخدم خط الجهاز */"


# ---------------------------------------------------------------- البناء
def build(client_path, out_dir=None, base_url=""):
    warnings = []

    def warn(message):
        warnings.append(message)

    client = load_client(client_path)
    client_dir = os.path.dirname(os.path.abspath(client_path))
    slug = os.path.splitext(os.path.basename(client_path))[0]
    slug = re.sub(r"[^A-Za-z0-9_-]+", "-", slug).strip("-") or "site"
    if out_dir is None:
        out_dir = os.path.join(REPO, "dist", slug)
    out_dir = os.path.abspath(out_dir)

    business = client.get("business") or {}
    name = (business.get("name") or "").strip()
    if not name:
        raise SystemExit(
            "الخانة business.name فاضية — الموقع مش هيتعمل من غير اسم الشركة.\n"
            "افتح %s وزوّد الاسم." % client_path
        )

    contact = client.get("contact") or {}
    country_code = str(contact.get("country_code") or "20").strip()
    phones = [str(p).strip() for p in (contact.get("phones") or []) if str(p).strip()]
    whatsapp = str(contact.get("whatsapp") or "").strip()
    facebook = str(contact.get("facebook") or "").strip()
    email = str(contact.get("email") or "").strip()
    address = str(contact.get("address") or "").strip()
    contact_note = str(contact.get("note") or "").strip()

    if not phones and not whatsapp:
        warn("مفيش أي رقم تليفون ولا واتساب — أزرار التواصل مش هتظهر.")

    parts = load_partials()
    images = prepare_images(client, client_dir, out_dir, warn)

    brand = dict(DEFAULT_BRAND)
    brand.update(client.get("brand") or {})
    brand.setdefault("primary", DEFAULT_BRAND["primary"])
    brand.setdefault("accent", DEFAULT_BRAND["accent"])

    seo = client.get("seo") or {}
    site_url = str(seo.get("url") or "").strip()
    if not site_url and base_url:
        site_url = base_url.rstrip("/") + "/" + slug + "/"
    if site_url and not site_url.endswith("/"):
        site_url += "/"

    headings = client.get("headings") or {}
    hero = client.get("hero") or {}
    cta = client.get("cta") or {}
    services = [s for s in (client.get("services") or []) if isinstance(s, dict) and str(s.get("title") or "").strip()]
    facts = [f for f in (client.get("facts") or []) if isinstance(f, dict) and str(f.get("title") or "").strip()]
    why = [w for w in (client.get("why") or []) if isinstance(w, dict) and str(w.get("title") or "").strip()]
    areas = [str(a).strip() for a in (client.get("areas") or []) if str(a).strip()]

    tagline = (business.get("tagline") or "").strip()
    description = (business.get("description") or "").strip()
    short_name = (business.get("short_name") or "").strip()

    # --- الأزرار والتواصل
    primary_phone = phones[0] if phones else ""
    call_link = tel_link(primary_phone, country_code) if primary_phone else ""
    wa_link = "https://wa.me/" + wa_href(whatsapp or primary_phone, country_code) if (whatsapp or primary_phone) else ""

    phone_items = []
    for index, phone in enumerate(phones):
        phone_items.append(render(parts["phone"], {
            "phone_href": tel_link(phone, country_code),
            "phone_display": display_phone(phone),
            "phone_class": "" if index == 0 else " alt",
        }))
    contact_phone_items = []
    footer_phone_items = []
    for phone in phones:
        item_ctx = {
            "phone_href": tel_link(phone, country_code),
            "phone_display": display_phone(phone),
        }
        contact_phone_items.append(render(parts["contact_phone"], item_ctx))
        footer_phone_items.append(render(parts["footer_phone"], item_ctx))

    # --- الخدمات
    service_cards = []
    for service in services:
        service_cards.append(render(parts["card"], {
            "service_icon": icon_svg(service.get("icon")),
            "service_title": service.get("title"),
            "service_text": service.get("text") or service.get("description") or "",
        }))

    # --- ليه إحنا
    why_items = []
    for index, item in enumerate(why, start=1):
        why_items.append(render(parts["why"], {
            "why_num": "%02d" % index,
            "why_title": item.get("title"),
            "why_text": item.get("text") or item.get("description") or "",
        }))

    # --- نقاط الهيرو
    fact_items = []
    for fact in facts:
        fact_items.append(render(parts["fact"], {
            "fact_title": fact.get("title"),
            "fact_sub": fact.get("sub") or fact.get("text") or "",
        }))

    # --- معرض الصور
    gallery_items = []
    for shot in images["gallery"]:
        gallery_items.append(render(parts["shot"], {
            "shot_src": shot["src"],
            "shot_alt": shot["alt"] or ("%s — صورة من أعمالنا" % name),
        }))

    # --- اللوجو
    if images["logo"]:
        logo_html = '<img src="%s" alt="%s" width="40" height="40" loading="eager">' % (
            e(images["logo"]), e(name))
    else:
        initial = name.strip()[0] if name.strip() else "؟"
        logo_html = '<span class="brand-initial" aria-hidden="true">%s</span>' % e(initial)

    # --- صورة الهيرو
    hero_photo = ""
    if images["hero"]:
        hero_photo = '<div class="hero-photo" style="background-image:url(\'%s\')" aria-hidden="true"></div>' % e(images["hero"])

    # --- صورة الشير
    og_image = images["og"] or images["hero"]
    og_image_url = (site_url + og_image) if (og_image and site_url) else ""

    # --- اللينكات في القائمة
    nav_links = []
    labels = client.get("labels") or {}
    pages_nav = [("index.html", labels.get("home") or "الرئيسية")]
    pages_nav.append(("about.html", labels.get("about") or "من نحن"))
    if services:
        pages_nav.append(("services.html", labels.get("services") or "خدماتنا"))
    if images["gallery"]:
        pages_nav.append(("work.html", labels.get("work") or "أعمالنا"))
    pages_nav.append(("contact.html", labels.get("contact") or "تواصل معانا"))
    nav_links = site_pages.nav_html(pages_nav, "index.html")

    # --- عنوان الصفحة والوصف
    title = str(seo.get("title") or "").strip()
    if not title:
        title = name + (" | " + tagline if tagline else "")
    meta_description = str(seo.get("description") or "").strip() or description
    if not meta_description:
        meta_description = name + (" — " + tagline if tagline else "")

    # --- JSON-LD
    schema = {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "name": name,
    }
    if short_name:
        schema["alternateName"] = short_name
    if description:
        schema["description"] = description
    if site_url:
        schema["url"] = site_url
        if og_image_url:
            schema["image"] = og_image_url
    if phones:
        schema["telephone"] = [tel_href(p, country_code) for p in phones]
    if facebook:
        schema["sameAs"] = [facebook]
    if email:
        schema["email"] = email
    postal = {"@type": "PostalAddress", "addressCountry": "EG"}
    if address:
        postal["streetAddress"] = address
    if areas:
        postal["addressLocality"] = areas[0]
        schema["areaServed"] = [{"@type": "AdministrativeArea", "name": a} for a in areas]
    schema["address"] = postal
    if services:
        schema["hasOfferCatalog"] = {
            "@type": "OfferCatalog",
            "name": "خدمات",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s.get("title")}}
                for s in services
            ],
        }

    ctx = {
        "lang": "ar",
        "dir": "rtl",
        "page_title": title,
        "meta_description": meta_description,
        "theme_color": brand["primary"],
        "site_url": site_url,
        "canonical_html": ('<link rel="canonical" href="%s">' % e(site_url)) if site_url else "",
        "og_url_html": ('<meta property="og:url" content="%s">' % e(site_url)) if site_url else "",
        "og_image_html": (
            '<meta property="og:image" content="%s">\n'
            '<meta property="og:image:alt" content="%s">\n'
            '<meta name="twitter:image" content="%s">'
            % (e(og_image_url), e(name), e(og_image_url))
        ) if og_image_url else "",
        "business_name": name,
        "business_short": short_name or name,
        "tagline": tagline,
        "description": description,
        "logo_html": logo_html,
        "hero_photo_html": hero_photo,
        "hero_kicker": (hero.get("kicker") or tagline),
        "hero_title": (hero.get("title") or name),
        "hero_highlight": (hero.get("highlight") or ""),
        "hero_text": (hero.get("text") or description),
        "hero_note": (hero.get("note") or ""),
        "hero_facts": "\n".join(fact_items),
        "has_facts": bool(fact_items),
        "hero_phone_items": "\n".join(phone_items),
        "has_phones": bool(phones),
        "call_link": call_link,
        "wa_link": wa_link,
        "has_wa": bool(wa_link),
        "facebook": facebook,
        "has_facebook": bool(facebook),
        "email": email,
        "has_email": bool(email),
        "address": address,
        "has_address": bool(address),
        "contact_note": contact_note,
        "has_contact_note": bool(contact_note),
        "areas_text": " · ".join(areas),
        "has_areas": bool(areas),
        "nav_links": nav_links,
        "service_cards": "\n".join(service_cards),
        "has_services": bool(service_cards),
        "gallery_items": "\n".join(gallery_items),
        "has_gallery": bool(gallery_items),
        "why_items": "\n".join(why_items),
        "has_why": bool(why_items),
        "contact_phone_items": "\n".join(contact_phone_items),
        "cta_kicker": (cta.get("kicker") or "تواصل معانا"),
        "cta_title": (cta.get("title") or ("عايز تبدأ مع %s؟" % name)),
        "cta_text": (cta.get("text") or ""),
        "cta_button": (cta.get("button") or "ابدأ محادثة واتساب"),
        "cta_secondary": (cta.get("secondary") or ""),
        "has_cta_text": bool(cta.get("text")),
        "has_cta_button": bool(wa_link),
        "has_cta_secondary": bool(cta.get("secondary")),
        "phone_display_first": display_phone(primary_phone),
        "footer_phone_items": "\n".join(footer_phone_items),
        "has_contact_card": bool(phones or wa_link),
        "hero_inner_class": "" if (phones or wa_link) else " solo",
        "services_heading": headings.get("services") or "إيه اللي بنقدمه",
        "services_sub": headings.get("services_sub") or "",
        "work_heading": headings.get("work") or "صور من شغلنا",
        "work_sub": headings.get("work_sub") or "",
        "why_heading": headings.get("why") or "ليه تختارنا",
        "why_sub": headings.get("why_sub") or "",
        "labels_services": (client.get("labels") or {}).get("services") or "خدماتنا",
        "labels_work": (client.get("labels") or {}).get("work") or "أعمالنا",
        "labels_why": (client.get("labels") or {}).get("why") or "ليه إحنا",
        "labels_contact": (client.get("labels") or {}).get("contact") or "تواصل معانا",
        "footer_note": (business.get("footer_note") or tagline or description),
        "schema_json": json.dumps(schema, ensure_ascii=False, indent=2),
        "favicon_html": favicon_html(brand),
        "skip_href": "#services" if services else "#contact",
        "fontface_css": "",
        "theme_css": theme_css(brand),
        "year": str(date.today().year),
        "year_short": str(date.today().year),
    }

    page = render(read(os.path.join(TPL_DIR, "index.html")), ctx)

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page)

    # --- الستايل: نفس ملف القالب + تعريف الخط + ستايل الصفحات الداخلية
    fontface = prepare_fonts(out_dir, warn)
    styles = read(os.path.join(TPL_DIR, "styles.css")).replace("@@FONTFACE@@", fontface)
    pages_css_path = os.path.join(TPL_DIR, "pages.css")
    if os.path.exists(pages_css_path):
        styles = styles + "\n" + read(pages_css_path)
    with open(os.path.join(out_dir, "styles.css"), "w", encoding="utf-8") as fh:
        fh.write(styles)

    shutil.copyfile(os.path.join(TPL_DIR, "script.js"), os.path.join(out_dir, "script.js"))

    # --- الصفحات الداخلية (من نحن / خدماتنا / أعمالنا / تواصل)
    built_pages = [("index.html", title, meta_description, "1.0")]
    inner = {
        "name": name,
        "tagline": tagline,
        "description": description,
        "logo_html": logo_html,
        "phones": [{"href": tel_link(p, country_code), "display": display_phone(p)} for p in phones],
        "call_link": call_link,
        "wa_link": wa_link,
        "wa_number": wa_href(whatsapp or primary_phone, country_code) if (whatsapp or primary_phone) else "",
        "facebook": facebook,
        "email": email,
        "address": address,
        "contact_note": contact_note,
        "areas": areas,
        "hours": [h for h in (client.get("hours") or [])
                  if isinstance(h, dict) and str(h.get("day") or "").strip()],
        "map_query": str((client.get("map") or {}).get("query") or "").strip() or address,
        "services": services,
        "why": why,
        "gallery": images["gallery"],
        "about": client.get("about") or {},
        "cta": cta,
        "labels": labels,
        "headings": headings,
        "footer_note": ctx["footer_note"],
        "brand_primary": brand["primary"],
        "theme_css": ctx["theme_css"],
        "favicon_html": ctx["favicon_html"],
        "schema_json": ctx["schema_json"],
        "site_url": site_url,
        "year": ctx["year"],
        "phone_display_first": ctx["phone_display_first"],
        "pages_nav": pages_nav,
        "icon_svg": icon_svg,
    }
    for inner_file, inner_title, inner_desc, inner_html in site_pages.build_all(inner):
        with open(os.path.join(out_dir, inner_file), "w", encoding="utf-8") as fh:
            fh.write(inner_html)
        priority = "0.8" if inner_file in ("services.html", "contact.html") else "0.6"
        built_pages.append((inner_file, inner_title, inner_desc, priority))

    # --- ملفات السيو
    if site_url:
        urls = []
        for page_file, _page_title, _page_desc, priority in built_pages:
            urls.append(
                "  <url>\n"
                "    <loc>%s%s</loc>\n"
                "    <lastmod>%s</lastmod>\n"
                "    <changefreq>monthly</changefreq>\n"
                "    <priority>%s</priority>\n"
                "  </url>\n" % (e(site_url), e(page_file), date.today().isoformat(), priority)
            )
        sitemap = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(urls)
            + "</urlset>\n"
        )
        with open(os.path.join(out_dir, "sitemap.xml"), "w", encoding="utf-8") as fh:
            fh.write(sitemap)
        robots = (
            "User-agent: *\n"
            "Allow: /\n"
            "\n"
            "Sitemap: %ssitemap.xml\n" % site_url
        )
    else:
        robots = "User-agent: *\nAllow: /\n"
        warn("seo.url فاضي — مفيش sitemap ولا لينك أساسي. حطّ لينك الموقع بعد النشر.")
    with open(os.path.join(out_dir, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write(robots)

    # .nojekyll بيمنع GitHub Pages من معالجة الملفات
    with open(os.path.join(out_dir, ".nojekyll"), "w", encoding="utf-8") as fh:
        fh.write("")

    return {
        "out_dir": out_dir,
        "warnings": warnings,
        "name": name,
        "services": len(services),
        "gallery": len(images["gallery"]),
        "why": len(why),
        "phones": len(phones),
        "site_url": site_url,
        "pages": [p[0] for p in built_pages],
    }


def _write_error_page(slug_dir, message):
    """لو بيانات عميل فيها خطأ: بنكتب صفحة عربية واضحة بدل ما الموقع يختفي."""
    os.makedirs(slug_dir, exist_ok=True)
    safe = e(message).replace("\n", "<br>")
    html_text = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>فيه خطأ في بيانات الموقع</title>
<style>
  body{margin:0;font-family:'Segoe UI',Tahoma,Arial,sans-serif;background:#FFF7E8;color:#0B2338;
       display:grid;place-items:center;min-height:100vh;padding:24px;line-height:1.9}
  .box{max-width:560px;background:#fff;border:1px solid #F0DFC0;border-radius:18px;padding:26px}
  h1{font-size:20px;margin:0 0 10px}
  p{color:#5C7186;font-size:15px;margin:0 0 14px}
  pre{background:#FBF6EC;border:1px solid #F0E2C8;border-radius:12px;padding:14px;
      white-space:pre-wrap;word-break:break-word;font-size:13.5px;color:#7A4B00}
</style>
</head>
<body>
  <div class="box">
    <h1>الموقع مش اتبنى — فيه خطأ في ملف بيانات العميل</h1>
    <p>افتح ملف العميل في مجلد <code>clients</code> وصلّح الغلطة دي، والموقع هيتبني لوحده تاني:</p>
    <pre>%s</pre>
  </div>
</body>
</html>
""" % safe
    with open(os.path.join(slug_dir, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(html_text)


def build_everything(out_root, base_url):
    """يبني كل ملفات العملاء اللي في مجلد clients/ ويطلّع صفحة بداية بكل المواقع."""
    clients_dir = os.path.join(REPO, "clients")
    if not os.path.isdir(clients_dir):
        print("مفيش مجلد clients")
        return 1
    files = sorted(f for f in os.listdir(clients_dir) if f.lower().endswith(".json"))
    os.makedirs(out_root, exist_ok=True)

    built = []
    failures = []
    for filename in files:
        path = os.path.join(clients_dir, filename)
        slug = re.sub(r"[^A-Za-z0-9_-]+", "-", os.path.splitext(filename)[0]).strip("-") or "site"
        try:
            result = build(path, os.path.join(out_root, slug), base_url)
        except SystemExit as exc:
            message = str(exc) or "خطأ غير معروف"
            message = message.replace(os.path.abspath(path), "clients/" + filename)
            failures.append((slug, message))
            _write_error_page(os.path.join(out_root, slug), message)
            continue
        except Exception as exc:  # noqa: BLE001 - بنكمل باقي العملاء
            message = "%s: %s" % (type(exc).__name__, exc)
            failures.append((slug, message))
            _write_error_page(os.path.join(out_root, slug), message)
            continue
        built.append({"slug": slug, "name": result["name"], "url": result["site_url"]})
        print("تم: %s  →  %s/  (%d صفحات)" % (result["name"], slug, len(result.get("pages") or [])))
        for warning in result["warnings"]:
            print("   تنبيه: %s" % warning)

    with open(os.path.join(out_root, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(site_pages.dashboard(built, base_url))

    builder_src = os.path.join(REPO, "builder")
    builder_out = os.path.join(out_root, "builder")
    if os.path.isdir(builder_src):
        if os.path.isdir(builder_out):
            shutil.rmtree(builder_out)
        shutil.copytree(builder_src, builder_out)

    with open(os.path.join(out_root, ".nojekyll"), "w", encoding="utf-8") as fh:
        fh.write("")

    print("")
    print("عدد المواقع اللي اتبنت: %d" % len(built))
    if failures:
        print("فيه %d ملف عميل فيه خطأ:" % len(failures))
        for slug, message in failures:
            print("  - %s: %s" % (slug, message.replace("\n", " ")))
    return 0


def main(argv):
    args = list(argv[1:])
    out_dir = None
    base_url = ""
    all_clients = False
    positional = []
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--out" and i + 1 < len(args):
            out_dir = args[i + 1]
            i += 2
            continue
        if arg == "--base-url" and i + 1 < len(args):
            base_url = args[i + 1].rstrip("/")
            i += 2
            continue
        if arg in ("--all", "-a"):
            all_clients = True
            i += 1
            continue
        if arg in ("-h", "--help"):
            print(__doc__.strip())
            return 0
        positional.append(arg)
        i += 1

    if all_clients:
        return build_everything(out_dir or os.path.join(REPO, "dist"), base_url)

    if not positional:
        print(__doc__.strip())
        return 0

    result = build(positional[0], out_dir, base_url)

    print("تم عمل الموقع: %s" % result["name"])
    print("المجلد: %s" % result["out_dir"])
    print("  خدمات: %d | صور شغل: %d | نقاط: %d | أرقام: %d"
          % (result["services"], result["gallery"], result["why"], result["phones"]))
    if result["site_url"]:
        print("  لينك الموقع بعد النشر: %s" % result["site_url"])
    if result["warnings"]:
        print("")
        print("تنبيهات:")
        for warning in result["warnings"]:
            print("  - %s" % warning)
    print("")
    print("افتح الملف ده في المتصفح: %s" % os.path.join(result["out_dir"], "index.html"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
