"""Mirror a verified published builder release into the Virginia Drafting Pages tree."""
import hashlib
import json
import re
import runpy
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from html import escape, unescape
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

SOURCE = "https://virginia-drafting-builder-plans.crantastic4.chatgpt.site"
PUBLIC = "https://virginiadrafting.com"
FOLDER = Path("house-plans")
STATE = Path(".github/builder-plan-files.json")
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
MARKER = "collection-version.txt"

# Retired exports must not return on a rollback or stale upstream release.
# Keep their .html routes, which local_plan_names.py turns into redirects.
RETIRED = {
    "Alder-Run-Ranch-Builder-Brief.pdf", "Cypress-Bend-Builder-Brief.pdf",
    "Heron-Reach-Concept.pdf", "Hickory-Landing-Builder-Brief.pdf",
    "Laurel-Trace-Builder-Brief.pdf",
    "alder-run-ranch-main-floor.svg", "cypress-bend-main-floor.svg",
    "heron-reach-main-floor.svg", "hickory-landing-main-floor.svg",
    "hickory-landing-upper-floor.svg", "laurel-trace-main-floor.svg",
    "laurel-trace-upper-floor.svg", "heron-reach.svg", "heron-reach.webp",
    "share-alder-run-ranch.jpg", "share-cypress-bend.jpg",
    "share-hickory-landing.jpg", "share-laurel-trace.jpg",
    "fentress-main-floor.svg", "fentress-front-elevation.svg",  # Superseded 32 ft drawing. Current variants are PNGs.
}


def fetch(path):
    req = Request(SOURCE + path, headers={"Cache-Control": "no-cache"})
    with urlopen(req, timeout=45) as response:
        if not response.geturl().startswith(SOURCE + "/"):
            raise ValueError("Unexpected source redirect")
        return response.read()


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def safe_name(name):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", name) or name == MARKER:
        raise ValueError("Invalid release filename")
    return name


def homepage(source, plans, files):
    gallery = files["index.html"]["text"]
    captions = {unescape(name): unescape(label) for name, label in re.findall(
        r"<figcaption><strong>([^<>]+)</strong><span>([^<>]+)</span></figcaption>", gallery)}
    rows = []
    for plan in sorted(plans, key=lambda p: int(p["Conditioned"].split()[0].replace(",", ""))):
        href = plan["path"]
        if not href.startswith("/house-plans/") or href.removeprefix("/house-plans/") not in files:
            raise ValueError("Missing plan page: " + href)
        bedrooms, baths = plan["Beds / baths"].split(" / ")
        garage = plan["Garage"].replace(" · ", ", ")
        specs = [("Footprint", plan["Footprint"]), ("Conditioned area", plan["Conditioned"]),
                 ("Bedrooms", bedrooms), ("Baths", baths), ("Garage", garage)]
        cells = "".join(f'<td data-label="{label}">{escape(value)}</td>' for label, value in specs)
        category = captions.get(plan["name"], "")
        summary = escape(" · ".join(x for x in [category, plan["Primary"] + " primary"] if x))
        rows.append(f'<tr><th scope="row"><a href="{escape(href)}">{escape(plan["name"])}</a><span>{summary}</span></th>{cells}</tr>')
    if not rows:
        raise ValueError("Empty home comparison")
    pattern = r'(<table\b[^>]*\bclass="plan-table"[^>]*>\s*<thead>.*?</thead>\s*<tbody>).*?(</tbody>\s*</table>)'
    result, count = re.subn(pattern, lambda m: m[1] + "\n" + "\n".join(rows) + "\n" + m[2], source, flags=re.S)
    if count != 1:
        raise ValueError("Expected one homepage plan comparison")
    return result


def sitemap(new_collection, old_collection):
    root = ET.parse("sitemap.xml")
    old_urls = {x.text for x in ET.fromstring(old_collection).iter(NS + "loc")}
    for entry in list(root.getroot()):
        if entry.findtext(NS + "loc") in old_urls:
            root.getroot().remove(entry)
    remaining = {x.text for x in root.iter(NS + "loc")}
    for entry in ET.fromstring(new_collection):
        loc = entry.findtext(NS + "loc") or ""
        if not loc.startswith(PUBLIC + "/house-plans/"):
            raise ValueError("Unexpected collection sitemap URL")
        if loc not in remaining:
            root.getroot().append(entry)
            remaining.add(loc)
    ET.register_namespace("", NS[1:-1])
    ET.indent(root)
    return ET.tostring(root.getroot(), encoding="utf-8", xml_declaration=True)


def sync():
    payload = fetch("/plan-release.json")
    version = checksum(payload)
    marker = FOLDER / MARKER
    previous = set(json.loads(STATE.read_text())) if STATE.exists() else set()
    if marker.exists() and marker.read_text().strip() == version and previous and previous.isdisjoint(RETIRED):
        print("Already synced:", version)
        return
    release = json.loads(payload)
    files = release["files"]
    if release["version"] != 1 or not {"index.html", "request-estimate.html", "sitemap.xml"} <= files.keys():
        raise ValueError("Incomplete release")
    reviewed = json.loads(Path("scripts/reviewed-floor-plans.json").read_text())
    for name in previous | files.keys():
        safe_name(name)
        if (FOLDER / name).is_symlink():
            raise ValueError("Unexpected symbolic link")
    files = {name: entry for name, entry in files.items() if name not in RETIRED}
    updated_home = homepage(Path("index.html").read_text(), release["plans"], files)
    old_map = (FOLDER / "sitemap.xml").read_bytes()
    with tempfile.TemporaryDirectory() as directory:
        staged = Path(directory)
        def stage(item):
            name, entry = item
            target = FOLDER / name
            if target.is_file():
                local_hash = checksum(target.read_bytes())
                # Keep a reviewed drawing while the upstream collection still serves its predecessor.
                if local_hash == entry["sha256"] or reviewed.get(name) == [entry["sha256"], local_hash]:
                    return
            if "text" in entry:
                data = entry["text"].encode()
            else:
                path = entry["source"]
                if not re.fullmatch(r"/(?:[A-Za-z0-9_-][A-Za-z0-9._-]*/)*[A-Za-z0-9_-][A-Za-z0-9._-]*", path):
                    raise ValueError("Invalid public source path")
                data = fetch(path)
            if checksum(data) != entry["sha256"]:
                raise ValueError("Published file changed during sync: " + name)
            (staged / name).write_bytes(data)
        with ThreadPoolExecutor(max_workers=6) as pool:
            list(pool.map(stage, files.items()))
        current_map = (staged / "sitemap.xml").read_bytes() if (staged / "sitemap.xml").exists() else old_map
        updated_map = sitemap(current_map, old_map)
        if checksum(fetch("/plan-release.json")) != version:
            raise ValueError("Builder site published again during sync")
        for path in staged.iterdir():
            shutil.copyfile(path, FOLDER / path.name)
    for name in previous - files.keys():
        (FOLDER / name).unlink(missing_ok=True)
    Path("index.html").write_text(updated_home)
    Path("sitemap.xml").write_bytes(updated_map)
    STATE.write_text(json.dumps(sorted(files), indent=2) + "\n")
    marker.write_text(version + "\n")
    print(f"Verified {len(files)} files and {len(release['plans'])} plans. Release {version}.")


def verify_selected_portfolio_samples():
    """Prevent superseded or excluded project excerpts returning during a sync."""
    selected = {
        "work-samples-revit-perspectives.jpg",
        "work-samples-residential-elevations.jpg",
        "work-samples-dimensioned-floor-plan.jpg",
        "work-samples-construction-details.jpg",
        "work-samples-elevation-and-cornice.jpg",
    }
    obsolete = {
        "work-samples-working-elevation.jpg",
        "work-samples-dimensioned-plan.jpg",
        "work-samples-construction-detail.jpg",
        "work-samples-redline-elevation.jpg",
        "work-samples-redline-plan.jpg",
    }
    if not all((FOLDER / name).is_file() for name in selected):
        raise ValueError("The selected portfolio sample release is incomplete")
    if any((FOLDER / name).exists() for name in obsolete):
        raise ValueError("Superseded project samples must be removed before publishing")
    homepage = Path("index.html").read_text()
    if any(name in homepage for name in obsolete):
        raise ValueError("Homepage still refers to superseded project samples")
    for slug in ["fentress", "bells-mill", "mount-pleasant", "great-bridge", "centerville"]:
        if not (FOLDER / (slug + ".html")).is_file():
            raise ValueError("Renamed plan destination is missing: " + slug)
    # Individual plan pages must show their own exterior, never a shared portfolio sheet.
    for slug in ["fentress", "bells-mill", "mount-pleasant", "great-bridge", "centerville", "mill-creek-courtyard"]:
        page = (FOLDER / (slug + ".html")).read_text()
        if "portfolio-model" in page or "Actual drafting example" in page:
            raise ValueError("Shared portfolio image returned on plan page: " + slug)
    estimate = (FOLDER / "request-estimate.html").read_text()
    previews = re.findall(r'data-image="([^"]+)"', estimate)
    if any("/work-samples-" not in image for image in previews):
        raise ValueError("Estimate form contains an unapproved marketing preview")



if __name__ == "__main__":
    sync()
    runpy.run_path("scripts/lot_collections.py", run_name="__main__")
    runpy.run_path("scripts/real_work_previews.py", run_name="__main__")
    runpy.run_path("scripts/local_plan_names.py", run_name="__main__")
    verify_selected_portfolio_samples()
    runpy.run_path("scripts/services.py", run_name="__main__")
    runpy.run_path("scripts/estimate_flow.py", run_name="__main__")
    runpy.run_path("scripts/gallery_estimates.py", run_name="__main__")
    runpy.run_path("scripts/plan_guides.py", run_name="__main__")
    runpy.run_path("scripts/plan_tools.py", run_name="__main__")
    runpy.run_path("scripts/search_previews.py", run_name="__main__")
