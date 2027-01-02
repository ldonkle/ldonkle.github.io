"""Apply locally familiar plan names to public-only pages after a collection sync."""
from pathlib import Path
import re
ROWS = [('Heron Reach', 'Fentress', 'heron-reach', 'fentress'), ('Cypress Bend', 'Bells Mill', 'cypress-bend', 'bells-mill'), ('Alder Run Ranch', 'Mount Pleasant', 'alder-run-ranch', 'mount-pleasant'), ('Laurel Trace', 'Great Bridge', 'laurel-trace', 'great-bridge'), ('Hickory Landing', 'Centerville', 'hickory-landing', 'centerville')]

def write_redirects():
    """Keep old bookmarks working even if a future collection drops its aliases."""
    for _, current, old_slug, slug in ROWS:
        target = f"https://virginiadrafting.com/house-plans/{slug}.html"
        # JS keeps plan selections and anchors. The instant refresh also works
        # for crawlers and visitors without JS on static GitHub Pages.
        Path("house-plans", old_slug + ".html").write_text(f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<title>Plan moved | Virginia Drafting</title>
<link rel="canonical" href="{target}">
<script>location.replace("{target}" + location.search + location.hash);</script>
<meta http-equiv="refresh" content="0; url={target}">
</head><body>
<p>This plan has a new name. <a href="{target}">Open {current}</a>.</p>
</body></html>
""", encoding="utf-8")


def update():
    for path in [Path("index.html"), *Path("house-plans").glob("*.html"), *Path("house-plans").glob("*.js")]:
        # Keep the five old redirect routes alongside the working plan names.
        if path.name == 'ad-source.js':
            continue
        text = path.read_text()
        for previous, current, old_slug, slug in ROWS:
            # Canonical links and names move together; legacy redirect files keep their filenames.
            text = text.replace(previous, current).replace(old_slug, slug)
            text = text.replace(previous.replace(" ", "-"), current.replace(" ", "-"))
        # Retain former inquiry keys so bookmarked estimate links still select the plan.
        for previous, current, old_slug, slug in ROWS:
            text = text.replace('data-legacy="' + slug + '"', 'data-legacy="' + old_slug + '"')
        path.write_text(text)
    write_redirects()
    inquiry = Path("house-plans/lot-inquiry.js")
    if inquiry.exists():
        text = inquiry.read_text().replace("query.get('concept') !== 'fentress'", "!['fentress', 'heron-reach'].includes(query.get('concept'))")
        text = text.replace("['fentress', 'fentress']", "['fentress', 'heron-reach']")
        inquiry.write_text(text)
    home = Path("index.html")
    text = home.read_text()
    if 'alt="Luke Donkle"' not in text:
        photo = '<div class="owner"><img src="/house-plans/owner-photo.jpg" width="88" height="88" alt="Luke Donkle"><div><strong>Luke Donkle</strong><p>Owner · Chesapeake, Virginia</p></div></div>'
        text = re.sub(r'(<div class="actions">.*?</div>)', lambda m: m[1]+photo, text, count=1, flags=re.S)
        home.write_text(text)
    print("Applied local plan names and retained Luke's original portrait")

if __name__ == "__main__":
    update()
