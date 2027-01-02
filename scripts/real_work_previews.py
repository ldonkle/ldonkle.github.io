'''Keep public marketing previews grounded in actual project artifacts.'''
from pathlib import Path
import re

P=Path('house-plans');A='/house-plans/work-samples-'
SAMPLES = '/house-plans/work-samples.html'

HERO = (
    f'<figure class="plate"><a class="drawing" href="{SAMPLES}#perspective" aria-label="Enlarge the porch perspective">'
    f'<img src="{A}porch.jpg" width="2360" height="1458" fetchpriority="high" '
    'alt="Revit perspective of a gabled farmhouse with a standing seam roof over the front steps and porch."></a>'
    '<figcaption><div><strong>Gabled farmhouse</strong><span>Front porch perspective</span></div>'
    f'<a href="{SAMPLES}#perspective">View work samples</a></figcaption></figure>'
)

# The front approach is the same crop used in the gallery, from the full 4000 x 2589 sheet.
STYLE = '''<style id="work-sample-previews">
.builder-note{margin-top:2.1rem;background:var(--paper);padding:clamp(1.3rem,3.1vw,2.2rem);display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);align-items:center;gap:1.1rem 3.5rem;border-left:3px solid var(--pine)}
.builder-note h3{font-size:clamp(1.7rem,2.7vw,2.35rem);letter-spacing:-.035em}
.builder-note p{margin:.65rem 0 0;color:var(--muted);max-width:52ch}
.builder-note ul{list-style:none;padding:0;margin:0}
.builder-note a{display:block;padding:.6rem 0;font-weight:620;text-decoration:none;border-bottom:1px solid #bdccc2}
.builder-note a:hover{text-decoration:underline}
.contact .actions{justify-content:flex-end}
@media(max-width:850px){.builder-note{grid-template-columns:1fr}.contact .actions{justify-content:flex-start}}
@media(min-width:801px) and (max-width:1050px){.hero .actions .action{font-size:.93rem;padding-inline:.68rem}}
.hero .first-ideas{margin-top:.7rem}
@media(max-width:360px){.hero{padding-top:1.3rem}.hero h1{font-size:2.35rem}.hero .lede{font-size:1rem}}
@media(min-width:901px) and (max-width:1070px){.bar nav{gap:1rem;font-size:.92rem}.bar .action{padding-inline:.7em}}
@media(min-width:801px) and (max-height:820px){.hero{padding-block:2.5rem}.hero h1{font-size:clamp(2.8rem,4.35vw,4rem);max-width:16ch}}
.reply-note{font-size:.93rem;color:var(--muted);margin-top:.75rem}
.hero .owner{margin-top:1.25rem}
.hero .owner-links{margin-top:.15rem}
.experience-line{display:flex;align-items:center;gap:.75rem;font-weight:650;color:var(--pine);font-size:.83rem;letter-spacing:.12em;text-transform:uppercase;margin:0 0 .9rem}.experience-line::before{content:"";width:2.1rem;border-top:1px solid currentColor}@media(max-width:360px){.experience-line{font-size:.75rem;letter-spacing:.08em}}
.plate .drawing{background:white;padding:clamp(.8rem,1.8vw,1.65rem)}
.plate .drawing img{max-height:460px;object-fit:contain}
.plate .drawing:focus-visible{outline-offset:-4px}
.plate figcaption{flex-wrap:wrap;gap:.55rem 1rem}
.projects>a{display:block;min-width:0;color:var(--ink);text-decoration:none}
.projects .sample-art{display:flex;align-items:center;width:100%;aspect-ratio:1.5;padding:.55rem;border:1px solid var(--rule);background:#fff}
.projects img{width:100%;height:auto;aspect-ratio:auto;object-fit:contain;border:none}
.projects .sample-art>img{height:100%}
.projects figcaption{padding-top:.75rem}
.projects strong{font:1.33rem/1.18 Georgia,serif;letter-spacing:-.02em;color:var(--pine);text-decoration:underline;text-decoration-color:#9eafa5;text-decoration-thickness:1px}
.projects figcaption p{font-size:.94rem;line-height:1.5;color:var(--muted);margin-top:.4rem}
.projects>a:is(:hover,:focus-visible) .sample-art{border-color:var(--pine)}
.projects>a:is(:hover,:focus-visible) strong{text-decoration-color:currentColor;text-decoration-thickness:2px}
@media(max-width:800px){.plate .drawing img{max-height:340px}}
@media(max-width:650px){.projects{row-gap:1.5rem}.projects strong{font-size:1.15rem}.projects .sample-art{padding:.35rem}}
</style>'''


def figure(slug, stem, width, height, alt, title, copy):
    art = f'<img src="{A}{stem}.jpg" loading="lazy" width="{width}" height="{height}" alt="{alt}">'
    return (f'<a href="{SAMPLES}#{slug}"><figure><span class="sample-art">{art}</span>'
            f'<figcaption><strong>{title}</strong><p>{copy}</p></figcaption></figure></a>')


GALLERY = (
    '<section id="two" class="band"><div class="wrap"><div class="split"><h2>Work samples</h2>'
    f'<a href="{SAMPLES}#gallery">View all nine drawings</a></div>'
    + '<p class="about">I picked one drawing from each house. You can open any of them to take a closer look.</p>'
    '<div class="projects">'
    + figure('floor-plan', 'first-floor', 4080, 4655, 'First floor with wall dimensions, window sizes and ceiling heights.', 'Dimensioned floor plan', 'Wall dimensions and window sizes.')
    + figure('gable', 'gable', 3399, 1259, 'A two-story home with a stone base, three dormers and contrasting siding.', 'Gabled front', 'Dormers above a covered entry.')
    + figure('detail', 'cornices', 3149, 1565, 'Two roof edges with different overhangs and trim profiles.', 'Cornice sections', 'Fascia, soffit and siding at the eaves.')
    + figure('elevation', 'cottagefront', 3440, 1986, 'Front elevation with material notes and roof pitches.', 'Stone porch', 'Stone arches and cedar trim.')
    + '</div></div></section>'
)


# Keep the homepage introduction and service links in step with the plan collection.
INTRO = '''<div><p class="experience-line">20 years of experience</p><h1>Custom house plans &amp; residential drafting</h1>
<p class="lede">Based in Chesapeake, Virginia, I draw house plans and prepare construction drawings for homeowners and builders across Hampton Roads and nationwide.</p>
<p class="lede first-ideas">A sketch, a plan you’d like to change or a few ideas are enough to get started.</p>
<div class="actions"><a class="action primary" href="/house-plans/request-estimate.html">Get a free estimate</a><a class="action secondary" href="/house-plans/builder-drafting-services.html">For home builders</a></div>
<p class="reply-note">I’ll reply by email within 1–2 business days. <a href="/house-plans/residential-drafting.html#how-it-works">How it works</a></p>'''
REVISION = '''<article><h3>Plan revisions</h3><p>Say you want a bigger kitchen but the back wall needs to stay where it is. Mark that on your plan and I’ll see where we can pick up the space.</p><a href="/house-plans/request-estimate.html?plan=existing-plan-revision">Send me your changes</a><br><a href="/house-plans/alternate-front-elevations.html">See different fronts</a></article>'''
PLAN_INTRO = '''<section id="house-plans" class="band"><div class="wrap"><div class="split"><h2>House plans</h2><a href="/house-plans/">Browse house plans</a></div>
<p class="about plan-intro">If you like one of these plans, tell me what you’d change. I can also <a href="/house-plans/request-estimate.html?plan=custom-house-plan">draw a custom plan from scratch</a>.</p>'''
DESCRIPTION = '''<meta name="description" content="Custom house plans, plan revisions and construction drawings for homeowners and builders in Hampton Roads, Virginia, and nationwide. Get a free estimate.">'''


MOBILE_NAV = """<link rel="stylesheet" href="/house-plans/mobile-nav.css?v=1">
<script src="/house-plans/mobile-nav.js?v=1" defer></script>"""
BUILDER = """<article><h3>For builders</h3><p>If you’re building the same house a few lots down, I can draw a different front or revise the plan to fit the lot. I also redraw CAD plans in Revit.</p><a href="/house-plans/cad-to-revit-for-builders.html">CAD to Revit for builders</a><br><a href="/house-plans/request-estimate.html?plan=builder-drafting">Request a builder estimate</a></article>"""


def drafting_sections(s):
    s = re.sub(r'<meta name="description"[^>]*>', DESCRIPTION, s, count=1)
    s = s.replace('<a href="#services">Services</a>',
                  '<a href="/house-plans/residential-drafting.html">Services</a>')
    s = re.sub(r'(<section id="one"[^>]*>).*?(?=<div class="owner">)',
               lambda m: m[1] + '\n' + INTRO + '\n', s, count=1, flags=re.S)
    s = re.sub(r'<p class="staff-work">.*?</p>', '', s)
    s = re.sub(r'(<h3>Custom house plans</h3><p>).*?(</p>)',
               r'\g<1>Which rooms do you want downstairs? If you’d like the pantry right off the garage so you don’t have to carry groceries across the house, tell me that too.\g<2>', s, count=1)
    s = re.sub(r'<article><h3>(?:CAD to Revit|For builders)</h3>.*?</article>', BUILDER, s, count=1, flags=re.S)
    s = s.replace('Conditioned area', 'Heated area').replace('conditioned area', 'heated square footage')
    s = s.replace('>Ask about a custom house plan</a>', '>Send me your ideas</a>')
    s = s.replace('>Explore builder services</a>', '>How I work with builders</a>')
    s = s.replace('<a class="action primary" href="/house-plans/request-estimate.html">Request an estimate</a></nav>',
                  '<a href="/house-plans/builder-drafting-services.html">For builders</a></nav>')
    if 'mobile-nav.css' not in s:
        s = s.replace('</head>', MOBILE_NAV + '\n</head>', 1)
    s = re.sub(r'(<h2>What are you planning\?</h2><p>).*?(</p>)',
               r'\g<1>Tell me where you’re building and what you have in mind. If you have a sketch, you can take a photo with your phone and send it with your request.\g<2>', s, count=1)
    s = re.sub(r'<article><h3>Plan revisions</h3>.*?</article>', REVISION, s, count=1, flags=re.S)
    return re.sub(r'<section id="house-plans"[^>]*>.*?<p class="about plan-intro">.*?</p>',
                  PLAN_INTRO, s, count=1, flags=re.S)


def update():
 home=Path('index.html');s=home.read_text(encoding='utf-8')
 s=drafting_sections(s)
 s=re.sub(r'<figure class="plate">.*?</figure>',HERO,s,flags=re.S)
 s=re.sub(r'<section id="two".*?</section>',GALLERY,s,flags=re.S)
 s=s.replace('<a href="#services">Services</a>','<a href="#services">Services</a><a href="/house-plans/work-samples.html">Work samples</a>') if '/house-plans/work-samples.html">Work samples</a>' not in s else s
 s=re.sub(r'<style id="work-sample-previews">.*?</style>\s*','',s,flags=re.S)
 s=s.replace('</head>', STYLE + '\n</head>', 1)
 s=re.sub(r'(<meta[^>]+property="og:image"[^>]+content=")[^"]+',r'\g<1>https://virginiadrafting.com'+A+'porch.jpg',s)
 home.write_text(s,encoding='utf-8')
 # Collection pages are generated from this script after every sync.
 replacements={'/house-plans/fentress.webp':'/house-plans/fentress.svg','fentress.webp':'fentress.svg','/house-plans/attached-housing-duplex-concept.jpg':'/house-plans/attached-housing-duplex-layout.svg'}
 for name in ['shallow-lot-house-plans.html','narrow-lot-house-plans.html']:
  p=P/name
  if not p.exists():continue
  text=p.read_text()
  for old,new in replacements.items():text=text.replace(old,new)
  text=re.sub(r'(<img[^>]+src="[^"]+(?:fentress|duplex-layout)\.svg"[^>]*alt=")[^"]*',r'\g<1>Concept floor drawing for discussion. Not a photograph of a completed house.',text)
  p.write_text(text)
 # Keep the lot collection generator from reintroducing staged renderings.
 p=Path('scripts/lot_collections.py');s=p.read_text().replace('fentress.webp','fentress.svg').replace('attached-housing-duplex-concept.jpg','attached-housing-duplex-layout.svg');p.write_text(s)
 # Use approved documents for the remaining overview and lot-page marketing images.
 for name in ["shallow-lot-house-plans.html", "narrow-lot-house-plans.html"]:
     path = P / name
     if not path.exists():
         continue
     page = path.read_text()
     if 'id="approved-drawing-example"' not in page:
         example = ('<figure id="approved-drawing-example" style="margin:1.5rem 0;max-width:780px">'
                    '<a href="/house-plans/work-samples.html"><img style="display:block;width:100%;height:auto" '
                    'src="/house-plans/work-samples-residential-elevations.jpg" '
                    'alt="Residential elevation from my work samples"></a>'
                    '<figcaption>Here’s an elevation I drew for another house. The plans you can compare are below.</figcaption></figure>')
         page = re.sub(r'(</h1>)', lambda m: m[1] + example, page, count=1)
     page = re.sub(r'(<meta[^>]+property="og:image"[^>]+content=")[^"]+',
                   r'\g<1>https://virginiadrafting.com/house-plans/work-samples-residential-elevations.jpg', page)
     path.write_text(page)

 print('Applied actual-work previews to homepage and concept collections')

if __name__=='__main__':update()
