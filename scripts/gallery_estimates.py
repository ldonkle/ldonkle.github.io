"""Keep the service selected when a visitor detours through work samples."""
from pathlib import Path
import re

P = Path("house-plans")
GALLERY = "/house-plans/work-samples.html"
SERVICE = {
    "custom-house-plans": "custom-house-plan",
    "house-plan-modifications": "existing-plan-revision",
    "builder-drafting-services": "builder-drafting",
    "cad-to-revit-for-builders": "cad-to-revit",
    "shallow-lot-house-plans": "custom-house-plan",
    "narrow-lot-house-plans": "custom-house-plan",
}


def update():
    # Mobile links are rebuilt on each menu open. Reuse the desktop link there.
    nav = P / "mobile-nav.js"
    nav.write_text(nav.read_text().replace(
        f'entry("Work samples", "{GALLERY}");',
        f"""const samples = desktop.querySelector('a[href^="{GALLERY}"]');
    entry("Work samples", samples?.href || "{GALLERY}");"""))
    # Only carry identifiers actually supported by the estimate form.
    keys = sorted(set(re.findall(r'<option\b[^>]* data-key="([a-z0-9-]+)"',
                                 (P / "request-estimate.html").read_text())))
    script = (f'<script src="/house-plans/gallery-estimates.js?v=1" '
              f'data-services="{" ".join(keys)}" defer></script>')
    for page in P.glob("*.html"):
        html = page.read_text()
        key = SERVICE.get(page.stem, page.stem)
        if key in keys:
            html = re.sub(r'(href="' + re.escape(GALLERY) + r')(?:\?plan=[a-z0-9-]+)?(?=["#])',
                          rf'\1?plan={key}', html)
            html = html.replace("See more of my drawings (PDF)", "See more of my drawings")
        elif page.stem in ("work-samples", "request-estimate"):
            html = re.sub(r'<script src="/house-plans/gallery-estimates\.js[^>]*></script>\n?', '', html)
            html = html.replace('<script src="/house-plans/mobile-nav.js', script+'\n<script src="/house-plans/mobile-nav.js',1)
            if page.stem == "work-samples":
                html = html.replace("request-estimate.html?plan=drafting-work-samples", "request-estimate.html")
        else:
            continue
        html = html.replace("mobile-nav.js?v=1\"", "mobile-nav.js?v=2\"")
        page.write_text(html)


if __name__ == "__main__":
    update()
