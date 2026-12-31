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
    f'<a href="{SAMPLES}#perspective">View samples</a></figcaption></figure>'
)

# The front approach is the same crop used in the gallery, from the full 4000 x 2589 sheet.
STYLE = '''<style id="work-sample-previews">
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
    '<section id="two" class="band"><div class="wrap"><div class="split"><h2>Drawing samples</h2>'
    f'<a href="{SAMPLES}">View all samples</a></div>'
    '<p class="about">Each drawing comes from a different home. Select a sample to enlarge it.</p>'
    '<div class="projects">'
    + figure('perspective', 'porch', 2360, 1458, 'Square columns, railing and a standing seam roof at the front steps.', 'Porch perspective', 'Standing seam roof and porch posts.')
    + figure('elevation', 'cottagefront', 3440, 1986, 'An annotated front elevation with stone arches and a timber gable.', 'Front elevation', 'Stone arches and cedar trim.')
    + figure('detail', 'cornices', 3149, 1565, 'Two sections through the roof edge with fascia, soffit and trim dimensions.', 'Cornice sections', 'Fascia, soffit and siding at the eaves.')
    + figure('breezeway', 'approach', 1515, 598, 'A gabled carport and a covered walk leading to the side door.', 'Covered drive', 'A carport linked to the side entry.')
    + '</div></div></section>'
)


def update():
 home=Path('index.html');s=home.read_text(encoding='utf-8')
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
