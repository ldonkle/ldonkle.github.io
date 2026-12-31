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
.reply-note{font-size:.93rem;color:var(--muted);margin-top:.75rem}
.staff-work{font-size:.93rem;color:var(--muted);line-height:1.48;margin:.25rem 0 0;max-width:40ch}
.staff-work a{text-underline-offset:.22em;text-decoration-color:#95a699}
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
    + '<p class="about">Each drawing comes from a different home. Select a sample to see the details.</p>'
    '<div class="projects">'
    + figure('floor-plan', 'first-floor', 4080, 4655, 'First floor with wall dimensions, window sizes and ceiling heights.', 'Dimensioned floor plan', 'Wall dimensions and window sizes.')
    + figure('gable', 'gable', 3399, 1259, 'A two-story home with a stone base, three dormers and contrasting siding.', 'Gabled front', 'Dormers above a covered entry.')
    + figure('detail', 'cornices', 3149, 1565, 'Two roof edges with different overhangs and trim profiles.', 'Cornice sections', 'Fascia, soffit and siding at the eaves.')
    + figure('elevation', 'cottagefront', 3440, 1986, 'Front elevation with material notes and roof pitches.', 'Stone porch', 'Stone arches and cedar trim.')
    + '</div></div></section>'
)


# Keep the homepage introduction and service links in step with the plan collection.
INTRO = '''<div><p class="experience-line">20 years of experience</p><h1>Residential drafting</h1>
<p class="lede">I draw custom house plans and prepare construction drawings for homeowners and builders nationwide. I can also revise an existing floor plan or draw a different front elevation.</p>
<div class="actions"><a class="action primary" href="/house-plans/request-estimate.html">Get a free estimate</a><a class="action secondary" href="/house-plans/residential-drafting.html#how-it-works">How it works</a></div>
<p class="reply-note">I’ll reply by email within 1–2 business days.</p>'''
REVISION = '''<article><h3>Plan revisions</h3><p>I can move the garage entry, rework a bedroom suite or give the same floor plan a different look from the street.</p><a href="/house-plans/request-estimate.html?plan=existing-plan-revision">Request a plan revision</a><br><a href="/house-plans/alternate-front-elevations.html">See alternate front elevations</a></article>'''
PLAN_INTRO = '''<section id="house-plans" class="band"><div class="wrap"><div class="split"><h2>Explore the house plans</h2><a href="/house-plans/">Browse house plans</a></div>
<p class="about plan-intro">I can adapt one of these layouts to your lot or <a href="/house-plans/request-estimate.html?plan=custom-house-plan">draw a custom plan from scratch</a>.</p>'''
DESCRIPTION = '''<meta name="description" content="Residential drafting nationwide by Luke Donkle. 20 years of experience with custom house plans, revisions and construction drawings. Get a free estimate.">'''


def drafting_sections(s):
    s = re.sub(r'<meta name="description"[^>]*>', DESCRIPTION, s, count=1)
    s = s.replace('<a href="#services">Services</a>',
                  '<a href="/house-plans/residential-drafting.html">Services</a>')
    s = re.sub(r'(<section id="one"[^>]*>).*?(?=<div class="owner">)',
               lambda m: m[1] + '\n' + INTRO + '\n', s, count=1, flags=re.S)
    # Keep the owner’s background with the portrait on every collection refresh.
    s = re.sub(r'<p class="staff-work">.*?</p>', '', s)
    s = s.replace('<nav class="owner-links"', '<p class="staff-work">I drafted townhome plans while on staff at <a href="/house-plans/builder-drafting-services.html#about-luke">John Wieland Homes and Neighborhoods</a>.</p><nav class="owner-links"', 1)
    s = s.replace('Your request comes directly to me. All I need to start is your email and a short description. If you have a sketch or lot dimensions, you can include those too. I’ll follow up by email.', 'I work remotely from Chesapeake, Virginia. Send me a short description of your project and where you’re building. I’ll reply by email within 1–2 business days.')
    s = re.sub(r'<article><h3>Plan revisions</h3>.*?</article>', REVISION, s, count=1, flags=re.S)
    return re.sub(r'<section id="house-plans"[^>]*>.*?<p class="about plan-intro">.*?</p>',
                  PLAN_INTRO, s, count=1, flags=re.S)


def update():
 home=Path('index.html');s=home.read_text(encoding='utf-8')
 s=drafting_sections(s)
 s=re.sub(r'<figure class="plate">.*?</figure>',HERO,s,flags=re.S)
 s=re.sub(r'<section id="two".*?</section>',GALLERY,s,flags=re.S)
 s=s.replace('<a href="#services">Services</a>','<a href="#services">Services</a><a href="/house-plans/work-samples.html">Work samples</a>') if '/house-plans/work-samples.html">Work samples</a>' not in s else s
 s=s.replace('See a CAD to Revit example','See Revit drawing samples')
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
                    'alt="Actual approved residential elevation sheet"></a>'
                    '<figcaption>Actual drafting sample from a separate client project. Concept choices are listed below.</figcaption></figure>')
         page = re.sub(r'(</h1>)', lambda m: m[1] + example, page, count=1)
     page = re.sub(r'(<meta[^>]+property="og:image"[^>]+content=")[^"]+',
                   r'\g<1>https://virginiadrafting.com/house-plans/work-samples-residential-elevations.jpg', page)
     path.write_text(page)

 print('Applied actual-work previews to homepage and concept collections')

if __name__=='__main__':update()
