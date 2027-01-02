"""Build the public city guides and collections after each plan refresh."""
from html import escape
from pathlib import Path
import json
import re

PLANS = Path("house-plans")
BASE = "https://virginiadrafting.com/house-plans/"
HUB = "virginia-building-guides"
GUIDES = [{'slug': 'chesapeake',
  'city': 'Chesapeake',
  'title': 'What size house fits a Chesapeake lot?',
  'intro': 'On a cul-de-sac, a narrow street frontage can hide a surprisingly wide building site. '
           'A lot that tapers toward the backyard can do the opposite. Start with the shape of the '
           'land where the house will actually sit.',
  'sections': [{'title': 'Find the front setback on the survey',
                'body': 'Ask the seller for a recent survey and the recorded plat. Find the map '
                        'book and page number so you can refer to the same drawing when you call '
                        'the city. Ask where the city measures minimum lot width for your parcel. '
                        'Mark the required front setback on your copy and check the width there.'},
               {'title': 'Trace the whole house',
                'body': 'Confirm the zoning district and required yards with the city. Ask whether '
                        'special subdivision rules apply, especially in a cluster development. '
                        'Mark the side and rear setbacks and any easements on the survey. Measure '
                        'the remaining width at both the front and the back of your proposed '
                        'house. A garage might clear the side line while the rear corner of the '
                        'kitchen falls outside it.'},
               {'title': 'Test the driveway and porch together',
                'body': 'Draw the driveway to the garage doors and sketch the path to the front '
                        'steps. Allow space to turn into a side-entry garage. Ask how the covered '
                        'porch and any existing sheds count toward lot coverage. If the fit is '
                        'tight, compare a front-entry garage with a courtyard layout on the same '
                        'survey before choosing an elevation.'}],
  'links': [{'name': 'City of Chesapeake', 'url': 'https://www.cityofchesapeake.net/'}]},
 {'slug': 'virginia-beach',
  'city': 'Virginia Beach',
  'title': 'Planning a Virginia Beach home near water',
  'intro': 'A house can fit comfortably between the property lines and still need a different '
           'entrance. Before choosing a floor plan, find out how high the main floor may need to '
           'sit and where the front steps would land.',
  'sections': [{'title': 'Locate the house on the flood map',
                'body': 'Find the parcel in the Virginia Beach Map Center and check the flood zone '
                        'where you plan to build. If a boundary crosses the lot, mark the proposed '
                        'footprint on a survey and ask Planning & Community Development for a '
                        'written flood zone determination. Keep that response with the survey.'},
               {'title': 'Sketch the walk from the car to the kitchen',
                'body': 'Virginia Beach’s required extra height above the base flood elevation, '
                        'called freeboard, varies by location and flood zone. Ask which elevation '
                        'applies at your building site. Have your designer sketch a side view from '
                        'the driveway through the garage and into the house. Show the steps, '
                        'landings and any step-free route you want. Check how much space remains '
                        'for parking and storage.'},
               {'title': 'Reserve room for the backyard you want',
                'body': 'For a waterfront parcel, ask the city’s environmental team about the '
                        'Chesapeake Bay Preservation Area and Southern Rivers Watershed before '
                        'settling on a rear porch or pool. Bring a sketch that includes the deck, '
                        'steps and paths to the water. If the outdoor space is tight, compare a '
                        'recessed porch with one that projects beyond the back wall.'}],
  'links': [{'name': 'Find your parcel in the Virginia Beach Map Center',
             'url': 'https://virginiabeach.gov/services/map-center'},
            {'name': 'Request a flood zone determination',
             'url': 'https://planning.virginiabeach.gov/environment/floodplain-management/'},
            {'name': 'Check environmental reviews for new homes',
             'url': 'https://planning.virginiabeach.gov/permits/building/residential-building-permits'}]},
 {'slug': 'suffolk',
  'city': 'Suffolk',
  'title': 'Choosing a house plan for acreage in Suffolk',
  'intro': 'On a wooded parcel, the clearing you like best for the house might also be the best '
           'place for a septic drainfield. Find out how the property will get water and handle '
           'wastewater while you still have flexibility about the layout.',
  'sections': [{'title': 'Check both utility connections',
                'body': 'Give Suffolk Public Utilities Engineering the parcel number and road '
                        'name. Ask about water and sewer separately and find out where each '
                        'connection would be. If a line needs extending, ask a local contractor to '
                        'price that work before comparing house estimates. Keep a copy of the '
                        'utility response with the listing.'},
               {'title': 'Match the septic capacity to your bedrooms',
                'body': 'If the site needs septic, ask the seller for soil evaluations, permits '
                        'and a sketch of the proposed system. Check with Western Tidewater Health '
                        'District about records and any additional evaluation needed. Tell the '
                        'evaluator how many bedrooms you want, including a future guest room above '
                        'the garage. Ask what bedroom count the site can support.'},
               {'title': 'Compare two places for the house',
                'body': 'Mark the proposed well, drainfield and any reserve area on a copy of the '
                        'plat. Ask Suffolk Zoning about setbacks. Sketch one house closer to the '
                        'road and another farther back. For each, trace the driveway, utility '
                        'routes and a path for equipment to reach the septic system. Compare '
                        'clearing and driveway costs alongside the views and privacy each location '
                        'offers.'}],
  'links': [{'name': 'Ask Suffolk about water and sewer availability',
             'url': 'https://www.suffolkva.us/219/Engineering'},
            {'name': 'Find Western Tidewater well and septic resources',
             'url': 'https://www.vdh.virginia.gov/western-tidewater/environmental-health/'},
            {'name': 'Read how Virginia sizes septic systems by bedroom count',
             'url': 'https://www.vdh.virginia.gov/environmental-health/what-i-should-know-when-buying-a-house-with-an-onsite-system/'},
            {'name': 'Look up Suffolk zoning contacts and lot questions',
             'url': 'https://www.suffolkva.us/497/Zoning-Administration'}]}]

COLLECTIONS = {
    "one-story-house-plans": ("One-story house plans",
        "Keep every bedroom on the entry level. Compare homes with no garage, a single garage or a two-car garage and see how the depth affects your backyard."),
    "two-story-house-plans": ("Two-story house plans",
        "Compare a layout with all bedrooms upstairs and two with a downstairs primary suite. Trace the stairs on both plans to see how you’d get from the bedrooms to the laundry."),
    "first-floor-primary": ("House plans with first-floor primary suites",
        "Compare one-story layouts with homes that put the other bedrooms upstairs. Look at how far you’d walk from the primary suite to the kitchen, laundry and garage."),
}

# The illustration, dimensions and estimated areas come from the live plan pages.
# These notes describe the layouts. The first value identifies the primary floor.
NOTES = {
    "fentress": ("main", "The primary suite and the other two bedrooms sit at opposite ends of the house. Allow room for parking and a path to the porch because there’s no attached garage."),
    "bells-mill": ("main", "The primary suite overlooks the backyard. You enter from a one-car garage through the mudroom beside the laundry. Check the space behind the covered rear porch."),
    "mount-pleasant": ("main", "The kitchen is a short walk from the two-car garage. Mark the rear porch on your survey to see how much yard you’ll have left."),
    "great-bridge": ("upper", "All three bedrooms, a reading nook and the laundry share the upper floor. If the lot tapers, check the available width at both the front porch and back wall."),
    "centerville": ("main", "A study and the primary suite share the first floor. Upstairs, the loft opens to three bedrooms. Sketch how the front walk meets the driveway to the two-car garage."),
    "mill-creek-courtyard": ("main", "The study and primary suite sit on opposite sides of the foyer. Draw the turn into the courtyard garage on your survey before deciding how to place the house."),
}

CSS = """
.wrap{max-width:1240px}
.guide-intro{padding:clamp(2rem,5vw,4.5rem) 0 2.25rem}
.guide-intro h1{max-width:21ch;font-size:clamp(2.35rem,5.5vw,5.25rem);line-height:1.02;letter-spacing:-.055em;margin:.2em 0 .34em;text-wrap:balance}
.guide-intro p:not(.kicker){font-size:clamp(1.06rem,1.5vw,1.25rem);max-width:63ch;color:var(--muted)}
.guide-row{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.6fr);column-gap:5%;border-top:1px solid var(--line);padding:clamp(1.5rem,3vw,2.75rem) 0}
.guide-row h2,.plan-cards h2{font-size:clamp(1.8rem,3vw,2.8rem);line-height:1.1;letter-spacing:-.045em}
.guide-row p,.guide-row li,.plan-cards p{max-width:62ch;color:var(--muted);line-height:1.65}
.guide-row ul{margin:0;padding-left:1.2rem}
.guide-row li+li,.guide-row p+p,.guide-row .feature-links{margin-top:.8rem}
.guide-row a:not(.studio-action),.plan-cards a{text-underline-offset:4px;color:var(--green)}
.plan-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,315px),1fr));gap:clamp(1.25rem,2.7vw,2.75rem);margin-bottom:2.5rem}
.plan-cards article{display:flex;flex-direction:column}
.plan-cards img{width:100%;height:auto;aspect-ratio:3/2;object-fit:cover;margin-bottom:1rem}
.plan-cards h2{font-size:clamp(1.85rem,2.65vw,2.35rem)}
.plan-cards h2 a{text-decoration:none}
.plan-cards h2 a:hover{text-decoration:underline}
.plan-cards .measure{margin:.65rem 0;color:var(--green);font-weight:560;font-size:.92rem}
.plan-cards .feature-links{margin-top:auto;padding-top:1rem}
.portrait{width:112px;aspect-ratio:1;object-fit:cover;border-radius:50%;margin-bottom:1rem}
.foot-studio{flex-wrap:wrap;overflow-wrap:anywhere}
@media(max-width:730px){.guide-row{grid-template-columns:1fr;gap:.85rem}.guide-intro h1{font-size:clamp(2.16rem,9vw,3.25rem)}}
"""


def link(slug, text, anchor=""):
    return f'<a class="text-link" href="/house-plans/{slug}.html{anchor}">{escape(text)}</a>'


def row(title, content):
    return f'<section class="guide-row"><h2>{escape(title)}</h2><div>{content}</div></section>\n'


def page(slug, title, description, label, intro, body, image="work-samples-gable.jpg"):
    url = BASE + slug + ".html"
    source = (PLANS / "residential-drafting.html").read_text()
    mast = re.search(r'<header class="mast">.*?</header>', source, re.S)[0]
    related = {**{s: v[0] for s,v in COLLECTIONS.items()},
               "narrow-lot-house-plans": "Narrow-lot house plans",
               "shallow-lot-house-plans": "Shallow-lot house plans",
               HUB: "Building guides for Hampton Roads", "about": "About Luke Donkle"}
    links = "\n".join(link(s,t) for s,t in related.items() if s != slug)
    portrait = '<img class="portrait" src="/house-plans/owner-photo.jpg" alt="Luke Donkle" width="112" height="112">' if slug == "about" else ""
    heading = escape(title)
    meta = escape(description)
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{heading} | Virginia Drafting &amp; Detailing</title>
<meta name="description" content="{meta}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Virginia Drafting &amp; Detailing">
<meta property="og:title" content="{heading}">
<meta property="og:description" content="{meta}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}{escape(image)}">
<meta name="theme-color" content="#193c32">
<link rel="icon" href="/house-plans/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="/house-plans/site.css">
<link rel="stylesheet" href="/house-plans/mobile-nav.css?v=1">
<script src="/house-plans/mobile-nav.js?v=2" defer></script>
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{mast}
<main id="main" class="wrap">
<div class="guide-intro">{portrait}<p class="kicker"><i></i>{label}</p>
<h1>{heading}</h1><p>{escape(intro)}</p></div>
{body}
{row('Explore more', f'<div class="feature-links">{links}</div>')}
<section class="brief">
<div><h2>What do you have in mind?</h2><p>Tell me where you’re building and which rooms you need. I’ll reply by email within 1–2 business days.</p></div>
<a class="primary-link" href="/house-plans/request-estimate.html">Get a free estimate</a>
</section>
</main>
<footer class="wrap foot-studio"><span>Virginia Drafting &amp; Detailing LLC · Chesapeake, Virginia</span><a href="mailto:virginiadrafting@gmail.com">virginiadrafting@gmail.com</a></footer>
</body></html>
'''
    (PLANS / (slug+".html")).write_text(html)


def city_guides():
    summaries = {
        "chesapeake": "Check the width of a tapered lot, trace its setbacks and sketch a garage entrance before choosing a house plan in Chesapeake, Virginia.",
        "virginia-beach": "Check flood zones, floor elevation, entry steps and waterfront constraints before choosing a house plan in Virginia Beach.",
        "suffolk": "Compare locations for a new home on acreage in Suffolk, Virginia. Check water, sewer, septic capacity and access before choosing a floor plan.",
    }
    hub = ""
    for guide in GUIDES:
        city = guide["city"]
        key = guide["slug"]
        slug = key + "-building-guide"
        hub += row(city, f'<p>{escape(guide["intro"])}</p><div class="feature-links">{link(slug,guide["title"])}</div>')
        sections = "".join(row(s["title"], '<p>'+escape(s["body"])+'</p>') for s in guide["sections"])
        resources = "".join(f'<li><a href="{escape(v["url"])}">{escape(v["name"])}</a></li>' for v in guide["links"])
        notes = ""
        if key == "chesapeake":
            notes = "<p>Search the city site for residential development standards and new residential projects. Ask about required yards, lot coverage, parking and application documents.</p>"
        sections += row("Local resources",f'<ul>{resources}</ul>{notes}<p>Confirm current requirements for your parcel with the local office. Once you know your buildable dimensions, choose a <a href="/house-plans/#house-plans">house plan</a> and use its lot checker.</p>')
        page(slug, guide["title"], summaries[key], link(HUB,"Hampton Roads building guides"), guide["intro"], sections)
    intro = "Before you commit to a house plan, check your lot’s constraints. Choose a local guide for questions to ask and official resources."
    page(HUB, "Building a home in Hampton Roads", "Research a lot in Chesapeake, Virginia Beach or Suffolk. Find local resources for setbacks, flood elevations, utilities and septic systems.", "Virginia building guides", intro, hub)


def plan_collections():
    cards = {slug:[] for slug in COLLECTIONS}
    for slug, (primary, note) in NOTES.items():
        source = (PLANS / (slug+".html")).read_text()
        data = json.loads(re.search(r'id="plan-config">(.*?)</script>', source, re.S)[1])
        variants = data["exteriors"]
        street = data["drawings"][variants[0]["street"]]
        areas = sorted({v["area"] for v in variants}, key=lambda x:int(x.replace(",","")))
        floors = "two" if "upper" in variants[0] else "one"
        collections = [floors+"-story-house-plans"]
        if primary == "main":
            collections.append("first-floor-primary")
        art = escape(street["src"])
        card = f'''<article>
<a href="/house-plans/{slug}.html"><img src="{art}" loading="lazy" width="1536" height="1024" alt="{escape(street["alt"])}"></a>
<h2><a href="/house-plans/{slug}.html">{escape(data["name"])}</a></h2>
<p class="measure">{data["width"]}′ wide × {data["depth"]}′ deep<br>{' or '.join(areas)} sq ft heated (est.)</p>
<p>{escape(note)}</p>
<div class="feature-links">{link(slug,"View the plan")} {link(slug,"Check lot fit","#lot-fit")}</div>
</article>'''
        for key in collections:
            cards[key].append((card,street["src"].split("/")[-1]))
    for key, (title, description) in COLLECTIONS.items():
        content = '<div class="plan-cards">\n' + '\n'.join(c[0] for c in cards[key]) + '</div>'
        content += row("Comparing footprints", '<p>Use the width and depth available after setbacks and easements. Check the driveway and roof overhangs separately. The street views are illustrations. Each plan shows its floor layouts and alternate fronts.</p>')
        page(key, title, description, '<a href="/house-plans/#house-plans">All house plans</a>', description, content, cards[key][0][1])


def about():
    body = row("How to start", '<p>Start with what you already know. A survey gives us a place to test the footprint. If you’re still looking for land, it helps to know what you want to fit on it. Pick a couple of <a href="/house-plans/">floor plans</a> and tell me which rooms work for you and what you’d change.</p>')
    body += row("What I can help with", '<p>I can review your lot dimensions, <a href="/house-plans/house-plan-modifications.html">adapt a design</a> or <a href="/house-plans/custom-house-plans.html">draw a new plan</a>. Once we’ve agreed on what you need, I can quote the design and drafting work. Your builder prices construction.</p><p>I work by email and phone. Reach me at <a href="mailto:virginiadrafting@gmail.com">virginiadrafting@gmail.com</a>.</p><div class="feature-links">'+link("builder-drafting-services","Drafting for builders")+link("work-samples","View my work samples")+'</div>')
    page("about","About Luke Donkle","Meet Luke Donkle of Virginia Drafting & Detailing in Chesapeake, Virginia. Learn how to start a house plan with a sketch, a survey or a list of ideas.","Virginia Drafting &amp; Detailing","I run Virginia Drafting & Detailing in Chesapeake, Virginia. I design houses and prepare residential construction drawings for homeowners and builders. I put this collection together so you can try different layouts against your land before committing to a design.",body,"owner-photo.jpg")


if __name__ == "__main__":
    city_guides()
    plan_collections()
    about()
