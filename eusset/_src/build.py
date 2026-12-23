#!/usr/bin/env python3
"""Builds the static EUSSET mock-up site.

Each file in _src/pages/ is a page body with a metadata comment at the top.
This script wraps it in the shared header, sub-navigation and footer (the
equivalent of WordPress template parts) and writes the result to the eusset
folder. External links get target="_blank" automatically.

Run:  python3 _src/build.py
"""
import re, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / "_src" / "pages"

HUB = "https://hub.eusset.eu"
ACCOUNT = "https://www.eusset.eu/my-account/"

MAIN = [
    ("Digital Library", "digital-library.html", "library"),
    ("Conferences", "conferences.html", "conferences"),
    ("Summer School", "summer-school.html", "school"),
    ("Community", "community.html", "community"),
    ("Awards", "awards.html", "awards"),
    ("News", "news.html", "news"),
]

SUB = {
    "library": ("Digital Library", [
        ("Overview", "digital-library.html"),
        ("Report Series", "report-series.html"),
        ("Conference template", "template.html"),
    ]),
    "conferences": ("Conferences", [
        ("Overview", "conferences.html"),
        ("ECSCW", "ecscw.html"),
        ("Communities & Technologies", "ct.html"),
        ("infraHEALTH", "infrahealth.html"),
    ]),
    "community": ("Community", [
        ("Overview", "community.html"),
        ("About EUSSET", "about.html"),
        ("Manifesto", "manifesto.html"),
        ("Steering committee", "steering-committee.html"),
        ("Organisation", "organisation.html"),
        ("Hall of Fame", "hall-of-fame.html"),
        ("Colloquium", "colloquium.html"),
        ("Competence Network", "competence-network.html"),
        ("Early career", "early-career.html"),
        ("Membership", "membership.html"),
        ("Mailing list", "mailing-list.html"),
        ("Contact", "contact.html"),
    ]),
}

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css">
<script>try{{if(localStorage.getItem("eusset-theme")==="std")document.documentElement.classList.add("std")}}catch(e){{}}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<!-- WP: utility menu -->
<div class="top"><a href="{hub}">EUSSET Hub</a><a href="{account}">My account</a><a class="join" href="membership.html">Join</a><label class="theme-sw" title="Colour scheme"><span>Teal</span><input type="checkbox" role="switch" aria-label="Colour scheme: on = graphite, off = teal"><i></i><span>Graphite</span></label></div>
<!-- WP: header template part -->
<header><div class="wrap">
  <a class="logo" href="index.html"><img src="assets/eusset-logo.png" alt="EUSSET – European Society for Socially Embedded Technologies"></a>
  {hev}<nav class="main" aria-label="Main">{nav}</nav>
  <details class="mnav"><summary>Menu</summary><div>{mnav}</div></details>
</div></header>
<main id="main">
"""

FOOT = """</main>
<!-- WP: footer template part -->
<footer class="band"><div class="wrap">
  <div><a class="logo flogo" href="index.html"><img src="assets/eusset-logo.png" alt="EUSSET"></a><p style="margin-top:14px">EUSSET is an institute of Social Computing e.V., a non-profit association registered in Siegen, Germany.</p></div>
  <div><h3>Research</h3><a href="digital-library.html">Digital Library</a><a href="report-series.html">Report Series</a><a href="template.html">Conference template</a></div>
  <div><h3>Events</h3><a href="ecscw.html">ECSCW</a><a href="ct.html">C&amp;T</a><a href="infrahealth.html">infraHEALTH</a><a href="summer-school.html">Summer School</a><a href="colloquium.html">Colloquium</a></div>
  <div><h3>Community</h3><a href="{hub}">EUSSET Hub</a><a href="about.html">About EUSSET</a><a href="steering-committee.html">Steering committee</a><a href="membership.html">Membership</a><a href="awards.html">Awards</a><a href="news.html">News</a></div>
  <div><h3>Stay in touch</h3><a href="mailto:coreteam@eusset.eu">coreteam@eusset.eu</a><a href="mailing-list.html">Mailing list</a><a href="https://www.linkedin.com/company/eusset">LinkedIn</a><a href="https://www.facebook.com/groups/eusset">Facebook group</a><a href="contact.html">Contact</a></div>
</div><div class="wrap fine"><a href="privacy.html" style="display:inline">Privacy</a> · <a href="imprint.html" style="display:inline">Imprint</a></div></footer>
<script>(function(){{var h=document.documentElement,s=document.querySelector(".theme-sw input");if(!s)return;s.checked=!h.classList.contains("std");s.addEventListener("change",function(){{h.classList.toggle("std",!s.checked);try{{localStorage.setItem("eusset-theme",s.checked?"f":"std")}}catch(e){{}}}})}})();</script>
</body>
</html>
"""


def meta(src):
    m = re.match(r"\s*<!--(.*?)-->", src, re.S)
    data = {}
    if m:
        for line in m.group(1).strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                data[k.strip()] = v.strip()
        src = src[m.end():]
    return data, src


def external(s):
    def fix(m):
        tag = m.group(0)
        if "target=" in tag:
            return tag
        return tag[:-1] + ' target="_blank" rel="noopener">'
    return re.sub(r'<a\s[^>]*href="https?://[^"]*"[^>]*>', fix, s)


def build(path):
    m, body = meta(path.read_text(encoding="utf-8"))
    # optional header events strip: <!--hev-->…<!--/hev--> in the page body goes into the header
    hev = ""
    hm = re.search(r"<!--hev-->\n?(.*?)<!--/hev-->\n?", body, re.S)
    if hm:
        hev, body = hm.group(1), body[:hm.start()] + body[hm.end():]
    name = path.name
    section = m.get("section", "")
    title = m.get("title", "EUSSET")
    full_title = "EUSSET" if name == "index.html" else f"{title} · EUSSET"

    cur = ' aria-current="page"'
    nav = "".join(
        f'<a href="{h}"{cur if s == section else ""}>{l}</a>' for l, h, s in MAIN
    )
    mnav = "".join(f'<a href="{h}">{l}</a>' for l, h, _ in MAIN) + f'<a href="membership.html">Join EUSSET</a>'
    out = HEAD.format(title=html.escape(html.unescape(full_title)), desc=html.escape(html.unescape(re.sub("<[^>]+>", "", m.get("lead", title))), quote=True),
                      nav=nav, mnav=mnav, hub=HUB, account=ACCOUNT, hev=hev)

    if m.get("layout") == "home":
        out += body
    else:
        crumbs = '<a href="index.html">Home</a>'
        if m.get("crumb"):
            l, h = m["crumb"].split("|")
            crumbs += f' <span>/</span> <a href="{h}">{l}</a>'
        lead = f'<p>{m["lead"]}</p>' if m.get("lead") else ""
        extra = m.get("herohtml", "")
        # herofx: net-ecscw / net-ct  ->  calm host-city animation for that conference series
        fxv = m.get("herofx", "")
        net = fxv.startswith("net")
        fxset = fxv.split("-", 1)[1] if "-" in fxv else "all"
        fx = f'<canvas class="net" data-set="{fxset}" data-calm aria-hidden="true"></canvas>' if net else ""
        pills = "" if net else '<div class="pills" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>'
        out += f"""<section class="band phero">{fx}<div class="wrap">
  <div class="crumbs">{crumbs}</div>
  <h1>{title}</h1>
  {lead}{extra}
</div>{pills}</section>
"""
        if net:
            out += '<script src="assets/hero-net.js" defer></script>\n'
        body, _, after = body.partition("<!--after-->")
        sub = SUB.get(section)
        if sub and m.get("layout") != "full":
            label, items = sub
            links = "".join(
                f'<a href="{h}"{cur if h == name else ""}>{l}</a>' for l, h in items
            )
            out += f"""<section class="band"><div class="wrap layout">
  <nav class="subnav" aria-label="{label}"><b>{label}</b>{links}</nav>
  <div>{body}</div>
</div></section>
"""
        else:
            out += f'<section class="band"><div class="wrap">{body}</div></section>\n'
        out += after
    out += FOOT.format(hub=HUB)
    out = external(out)
    (ROOT / name).write_text(out, encoding="utf-8")
    return name


if __name__ == "__main__":
    built = [build(p) for p in sorted(PAGES.glob("*.html"))]
    print(f"Built {len(built)} pages:", ", ".join(built))
