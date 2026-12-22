#!/usr/bin/env python3
"""Build the Emily Ventura Designs site into _site/.

Content comes from content/*.json, which Emily edits in Pages CMS.
Photos come from assets/uploads/ (any size, jpg/png/webp/heic); this script
resizes them, works out each one's shape, and lays the portfolio out in rows
of equal height so nothing is cropped and every edge lines up.

    pip install pillow pillow-heif
    python3 tools/build.py            # writes _site/
"""
import hashlib
import html
import json
import shutil
from pathlib import Path

from PIL import Image, ImageOps

try:  # iPhone HEIC photos
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
CONFIG = json.loads((ROOT / "site.config.json").read_text())
HOME = json.loads((ROOT / "content/home.json").read_text())
PORT = json.loads((ROOT / "content/portfolio.json").read_text())
CONTACT = json.loads((ROOT / "content/contact.json").read_text())

DOMAIN = (CONFIG.get("domain") or "").strip()
NOINDEX = not DOMAIN  # keep search engines out until her own domain is live
DEFAULT_ALT = "A wedding planned and designed by Emily Ventura Designs"

e = lambda s: html.escape(str(s or ""), quote=True)  # everything from content is text, never markup


# --------------------------------------------------------------------------- photos
_cache = {}


def photo(path):
    """Resize one uploaded photo; return (base name, aspect ratio)."""
    if not path:
        return None
    if path in _cache:
        return _cache[path]
    src = ROOT / path.lstrip("/")
    if not src.is_file():
        print(f"warning: missing photo {path}")
        _cache[path] = None
        return None
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    digest = hashlib.sha1(src.read_bytes()).hexdigest()[:8]
    base = f"{src.stem[:48]}-{digest}"
    for width in (1600, 900):
        copy = im.copy()
        copy.thumbnail((width, width * 2))
        copy.save(OUT / "img" / f"{base}-{width}.webp", quality=82, method=5)
    _cache[path] = (base, im.width / im.height)
    return _cache[path]


def img(path, alt, sizes, eager=False, full=False):
    p = photo(path)
    if not p:
        return ""
    base, _ = p
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    data = f' data-full="img/{base}-1600.webp"' if full else ""
    return (f'<img src="img/{base}-1600.webp" srcset="img/{base}-900.webp 900w, img/{base}-1600.webp 1600w" '
            f'sizes="{sizes}" alt="{e(alt or DEFAULT_ALT)}" {load} decoding="async"{data}>')


# --------------------------------------------------------------------------- shared pieces
EMAIL = CONTACT.get("email", "")
PHONE = CONTACT.get("phone", "")
PHONE_HREF = "+1" + "".join(c for c in PHONE if c.isdigit())[-10:] if PHONE else ""
HANDLE = (CONTACT.get("instagram") or "").strip().lstrip("@").split("/")[-1]
INSTAGRAM = f"https://www.instagram.com/{HANDLE}/" if HANDLE else ""

IG_SVG = ('<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true">'
          '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/>'
          '<circle cx="17.4" cy="6.6" r=".9" fill="currentColor" stroke="none"/></svg>')


def head(title, desc, image_path, page):
    p = photo(image_path)
    base = f"https://{DOMAIN}/" if DOMAIN else ""
    og = f'<meta property="og:image" content="{base}img/{p[0]}-1600.webp">\n' if p else ""
    canonical = f'<link rel="canonical" href="https://{DOMAIN}/{"" if page == "index.html" else page}">\n' if DOMAIN else ""
    robots = '<meta name="robots" content="noindex">\n' if NOINDEX else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{robots}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
{og}<meta property="og:type" content="website">
{canonical}<link rel="icon" href="assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,400&family=Raleway:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="preload" href="assets/fonts/sauvage-regular.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="assets/css/site.css">
</head>
"""


def masthead(current):
    cur = lambda name: ' aria-current="page"' if current == name else ""
    ig = (f'\n    <a class="ig" href="{e(INSTAGRAM)}" target="_blank" rel="noopener" '
          f'aria-label="Emily Ventura Designs on Instagram">{IG_SVG}</a>') if INSTAGRAM else ""
    return f"""<header class="masthead">
  <nav class="left" aria-label="Primary">
    <a href="portfolio.html"{cur('portfolio')}>Portfolio</a>
  </nav>
  <a class="wordmark" href="./" aria-label="Emily Ventura Designs, home">
    <b>Emily Ventura</b>
    <span>Wedding Planner + Designer</span>
  </a>
  <nav class="right" aria-label="Secondary">
    <a href="contact.html"{cur('contact')}>Contact</a>{ig}
  </nav>
</header>
"""


def contact_lines(sep=True):
    items = []
    if EMAIL:
        items.append(f'<a href="mailto:{e(EMAIL)}">{e(EMAIL)}</a>')
    if PHONE:
        items.append(f'<a href="tel:{e(PHONE_HREF)}">{e(PHONE)}</a>')
    if HANDLE:
        items.append(f'<a href="{e(INSTAGRAM)}" target="_blank" rel="noopener">@{e(HANDLE)}</a>')
    joiner = '<span aria-hidden="true">·</span>\n    ' if sep else "\n    "
    return joiner.join(items)


def closing_block():
    line = CONTACT.get("closing_line")
    note = f'\n  <p class="contact__note reveal">{e(line)}</p>' if line else ""
    return f"""<section class="contact" id="contact">
  <h2 class="display reveal">{e(CONTACT.get("closing_heading"))}</h2>
  <div class="contact__lines reveal">
    {contact_lines()}
  </div>{note}
</section>
"""


def footer():
    ig = f'<a href="{e(INSTAGRAM)}" target="_blank" rel="noopener">Instagram</a>' if INSTAGRAM else ""
    return f"""<footer>
  <img class="logo" src="assets/logo-wine.webp" alt="Emily Ventura — Est. 2016 — Iconic Weddings" width="800" height="340" loading="lazy">
  <nav aria-label="Footer">
    <a href="./">Home</a><a href="portfolio.html">Portfolio</a><a href="contact.html">Contact</a>{ig}
  </nav>
  <span>&copy; <span id="yr">2026</span> Emily Ventura Designs</span>
</footer>
<script>document.getElementById('yr').textContent=new Date().getFullYear()</script>
<script src="assets/js/site.js" defer></script>
</body>
</html>
"""


# --------------------------------------------------------------------------- portfolio layout
def portfolio_rows(items):
    """Group photos, in Emily's order, into rows of equal height.

    A photo marked full width gets a row of its own. Otherwise photos are added
    to a row until it is wide enough (three portraits, two landscapes, or a mix).
    """
    rows, row, width = [], [], 0.0
    for it in items:
        p = photo(it.get("photo"))
        if not p:
            continue
        entry = (it, p)
        if it.get("full_width"):
            if row:
                rows.append(row)
            rows.append([entry])
            row, width = [], 0.0
            continue
        row.append(entry)
        width += p[1]
        if width >= 1.9 or len(row) == 3:
            rows.append(row)
            row, width = [], 0.0
    if row:
        rows.append(row)
    html_rows = []
    for row in rows:
        solo = " solo" if len(row) == 1 else ""
        total = sum(p[1] for _, p in row)
        figs = []
        for it, (base, ar) in row:
            share = ar / total
            sizes = f"(max-width: 900px) {round(100 * share)}vw, {round(min(100, 100 * share))}vw"
            figs.append(f'<figure style="--ar:{ar:.4f}">{img(it["photo"], it.get("description"), sizes, full=True)}</figure>')
        html_rows.append(f'  <div class="j-row{solo} reveal">{"".join(figs)}</div>')
    return "\n".join(html_rows)


# --------------------------------------------------------------------------- pages
OLD_PAGES = {
    "home": "",
    "about": "portfolio.html",
    "services": "",
    "destinations": "contact.html",
    "coming-soon": "",
    "privacy-policy": "",
}


def redirect_page(target):
    url = f"https://{DOMAIN}/{target}" if DOMAIN else (target or "./")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<title>Emily Ventura Designs</title>
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<script>location.replace("{url}")</script>
</head>
<body><p><a href="{url}">Continue to Emily Ventura Designs</a></p></body>
</html>
"""


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "img").mkdir(parents=True)
    shutil.copytree(ROOT / "assets/site", OUT / "assets")
    (OUT / ".nojekyll").write_text("")
    if NOINDEX:
        (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    else:
        (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: https://{DOMAIN}/sitemap.xml\n")
        (OUT / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"  <url><loc>https://{DOMAIN}/{p}</loc></url>\n" for p in ("", "portfolio.html", "contact.html"))
            + "</urlset>\n")

    desc = f"{HOME.get('headline', '')} Wedding planning and design. {HOME.get('tagline', '')}".strip()

    # home: one screen, the big photo and the headline
    home = head("Emily Ventura Designs — Wedding Planner + Designer", desc, HOME.get("photo"), "index.html")
    home += '<body class="home">\n' + masthead("home")
    home += f"""<main>
<section class="hero" aria-label="Introduction">
  <div class="hero__frame">
    {img(HOME.get("photo"), HOME.get("photo_description"), "100vw", eager=True)}
    <div class="hero__text">
      <h1 class="display">{e(HOME.get("headline"))}</h1>
      <p>{e(HOME.get("tagline"))}</p>
      <a class="link-line" href="contact.html">Contact</a>
    </div>
  </div>
</section>
</main>
<script src="assets/js/site.js" defer></script>
</body>
</html>
"""

    # portfolio: Meet Emily beside one photo, then every photo in even rows
    port = head("Portfolio — Emily Ventura Designs",
                "Weddings and celebrations planned and designed by Emily Ventura Designs.",
                PORT.get("about_photo") or HOME.get("photo"), "portfolio.html")
    port += "<body>\n" + masthead("portfolio")
    about_fig = img(PORT.get("about_photo"), PORT.get("about_photo_description"), "(max-width: 900px) 100vw, 66vw", full=True)
    port += f"""<main>
<section class="gallery" aria-label="Wedding photographs">
  <div class="g-row g-intro">
    <div class="intro" id="about">
      <span class="label label--cherry">Meet Emily</span>
      <p class="intro__lede">{e(PORT.get("about_text"))}</p>
      <p class="label">{e(HOME.get("tagline"))}</p>
    </div>
    {f"<figure>{about_fig}</figure>" if about_fig else ""}
  </div>
{portfolio_rows(PORT.get("photos") or [])}
</section>
</main>
"""
    port += closing_block() + footer()

    # contact
    contact = head("Contact — Emily Ventura Designs",
                   "Get in touch with Emily Ventura Designs: email, phone and Instagram.",
                   CONTACT.get("contact_page_photo"), "contact.html")
    contact += "<body>\n" + masthead("contact")
    rows = []
    if EMAIL:
        rows.append(f'<div><span class="label">Email</span><a href="mailto:{e(EMAIL)}">{e(EMAIL)}</a></div>')
    if PHONE:
        rows.append(f'<div><span class="label">Phone</span><a href="tel:{e(PHONE_HREF)}">{e(PHONE)}</a></div>')
    if HANDLE:
        rows.append(f'<div><span class="label">Instagram</span><a href="{e(INSTAGRAM)}" target="_blank" rel="noopener">@{e(HANDLE)}</a></div>')
    if CONTACT.get("location"):
        rows.append(f'<div><span class="label">Based in</span><span class="v">{e(CONTACT["location"])}</span></div>')
    contact_img = img(CONTACT.get("contact_page_photo"), CONTACT.get("contact_page_photo_description"),
                      "(max-width: 900px) 100vw, 50vw", eager=True)
    contact += f"""<main class="contact-page">
  <div class="contact-page__body">
    <span class="label label--cherry">Say hello</span>
    <h1 class="display">{e(CONTACT.get("contact_page_heading"))}</h1>
    <p>{e(CONTACT.get("contact_page_text"))}</p>
    <div class="details">
      {chr(10).join("      " + r if i else r for i, r in enumerate(rows))}
    </div>
  </div>
  {f'<div class="contact-page__img">{contact_img}</div>' if contact_img else ""}
</main>
"""
    contact += footer()

    for name, page in (("index.html", home), ("portfolio.html", port), ("contact.html", contact)):
        (OUT / name).write_text(page)
    # Addresses from her old Showit site, so Google and old links land on the new pages.
    for old, new in OLD_PAGES.items():
        (OUT / f"{old}.html").write_text(redirect_page(new))
    print(f"built {len(_cache)} photos into {OUT}")


if __name__ == "__main__":
    build()
