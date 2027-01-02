"""Update VirginiaDrafting.com's lot-size collections after a builder release."""
import re
from html import escape, unescape
from pathlib import Path

ROOT = Path("house-plans")
BASE = "/house-plans/"
FENTRESS = BASE + "fentress.html"
DUPLEX = BASE + "narrow-lot-duplex-plans.html"
LINKS = ('<a href="/house-plans/shallow-lot-house-plans.html">Shallow-lot house plans</a>'
         ' &nbsp;&middot;&nbsp; <a href="/house-plans/narrow-lot-house-plans.html">Narrow-lot house plans</a>')


def insert_once(source, anchor, fragment):
    if fragment in source:
        return source
    if source.count(anchor) != 1:
        raise ValueError("Could not locate " + anchor)
    return source.replace(anchor, fragment + anchor)


def write(path, content):
    if path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8")


def section(source, name, contents):
    start, end = f"<!-- {name} -->", f"<!-- /{name} -->"
    before, sep, after = source.partition(start)
    if not sep or end not in after:
        raise ValueError("Missing collection section: " + name)
    return before + start + contents + end + after.partition(end)[2]


def collect(index):
    figures = {url: (image, unescape(kind)) for url, image, kind in re.findall(
        r'<figure><a href="([^"]+)"><img [^>]*src="([^"]+)"[^>]*><figcaption><strong>[^<]+</strong><span>([^<]+)</span>',
        index)}
    figures.setdefault(FENTRESS, (BASE+"fentress-brick-cottage-street.jpg", "Single-story cottage"))
    plans = {}
    for row in re.findall(r'<tr\b[^>]*\bdata-width="[^"]+"[^>]*>.*?</tr>', index, re.S):
        link = re.search(r'<th[^>]*>\s*<a href="([^"]+)">([^<]+)</a>', row)
        if not link:
            continue
        url, name = link.groups()
        width, depth = [float(re.search(rf'data-{key}="([0-9.]+)"', row)[1]) for key in ("width", "depth")]
        image, kind = figures.get(url, ("", "House plan"))
        plans[url] = (unescape(name), width, depth, image, kind, Path(url).stem)
    if not plans:
        raise ValueError("Builder catalog has no dimensioned plans")
    plans.setdefault(FENTRESS, ("Fentress", 52, 38, BASE+"fentress-brick-cottage-street.jpg", "Single-story cottage", "fentress"))
    if (ROOT / Path(DUPLEX).name).is_file():
        plans.setdefault(DUPLEX, ("Narrow-lot duplex", 36, 40, BASE+"attached-housing-duplex-layout.svg", "Two-unit attached housing", "narrow-lot-duplex-plans"))
    return plans


def update_collections(plans):
    for category, axis in (("shallow", 2), ("narrow", 1)):
        path = ROOT / f"{category}-lot-house-plans.html"
        entries = sorted(((url,p) for url,p in plans.items() if p[axis] <= 40), key=lambda item:(item[1][axis],item[1][0]))
        cards, options = [], []
        for url, (name, width, depth, image, typ, key) in entries:
            dims = (f"{depth:g} ft deep &times; {width:g} ft wide" if category == "shallow"
                    else f"{width:g} ft wide &times; {depth:g} ft deep")
            picture = ""  # Concept cards stay text-only; approved portfolio imagery is shown separately.
            cards.append(f'<article><a class="plan-card" href="{escape(url, quote=True)}">{picture}<div><small>{escape(typ)}</small><h3>{escape(name)}</h3><p>{dims}</p></div></a></article>')
            options.append(f'<option value="{escape(name, quote=True)}" data-width="{width:g}" data-depth="{depth:g}" data-inquiry="{escape(key, quote=True)}">{escape(name)} &middot; {dims}</option>')
        html = section(path.read_text(encoding="utf-8"), "lot-cards", "\n".join(cards))
        write(path, section(html, "lot-options", "\n".join(options)))


def update():
    catalog = ROOT / "index.html"
    html = catalog.read_text(encoding="utf-8")
    plans = collect(html)
    browse = '<section class="service-work" id="lot-size"><div class="section-heading"><h2>House plans by lot size</h2></div><p>' + LINKS + '</p></section>\n'
    html = insert_once(html, '<section id="house-plans"', browse)
    if f'<a href="{FENTRESS}">Fentress</a>' not in html:
        row = (f'<tr data-width="52" data-depth="38" data-primary="Main"><th scope="row"><a href="{FENTRESS}">Fentress</a></th>'
               '<td data-label="Footprint">52&prime; &times; 38&prime;</td><td data-label="Conditioned">1,632 or 1,687 sq ft</td>'
               '<td data-label="Beds / baths">3 / 2</td><td data-label="Primary">Main floor</td><td data-label="Garage">None</td>'
               f'<td class="row-action"><a href="{FENTRESS}#lot-fit" data-fit-link="{FENTRESS}" aria-label="Check footprint fit for Fentress">Check fit</a></td></tr>')
        html = insert_once(html, '</tbody></table>', row)
    count = len(re.findall(r'<tr\b[^>]*\bdata-width=', html))
    html = re.sub(r'Showing all \d+ plans\.', f'Showing all {count} plans.', html, count=1)
    write(catalog, html)
    update_collections(plans)
    form = ROOT / "request-estimate.html"
    html = form.read_text(encoding="utf-8")
    html = insert_once(html, "</body>", '<script defer src="/house-plans/lot-inquiry.js"></script>\n')
    write(form, html)
    home = Path("index.html")
    html = home.read_text(encoding="utf-8")
    introduction = '<p id="browse-by-lot"><strong>House plans by lot size</strong><br>' + LINKS + '</p>\n'
    anchor = re.search(r'<(?:div|table)\b[^>]*class="(?:table-scroll|plan-table)"',html)
    if not anchor:
        raise ValueError("Missing homepage comparison")
    html = insert_once(html,anchor[0],introduction)
    if f'href="{FENTRESS}">Fentress</a>' not in html:
        row = (f'<tr><th scope="row"><a href="{FENTRESS}">Fentress</a><span>Single-story cottage</span></th>'
               '<td data-label="Footprint">52&prime; &times; 38&prime;</td><td data-label="Conditioned area">1,632 or 1,687 sq ft</td>'
               '<td data-label="Bedrooms">3</td><td data-label="Baths">2</td><td data-label="Garage">None</td></tr>')
        html = html.replace('<tbody>', '<tbody>\n' + row, 1)
    write(home, html)


if __name__ == "__main__":
    update()
