"""Keep public marketing previews grounded in actual project artifacts."""
from pathlib import Path
import re
P=Path('house-plans');A='/house-plans/work-samples-'

def figure(stem,title,copy):
 return f'<figure><a href="{A}{stem}.jpg" data-enlarge aria-label="Enlarge {title}"><img src="{A}{stem}.jpg" loading="lazy" width="640" height="430" alt="{title}. Anonymized actual project excerpt."></a><figcaption><strong>{title}</strong><p>{copy}</p></figcaption></figure>'

def update():
 home=Path('index.html');s=home.read_text()
 s=re.sub(r'<figure class="plate">.*?</figure>',f'<figure class="plate"><a class="drawing" href="/house-plans/work-samples.html" aria-label="Open actual project drawing samples"><img src="{A}revit-perspectives.jpg" width="1600" height="1132" alt="Actual Revit perspective sheet with the original Virginia Drafting title block. Client identification omitted."></a><figcaption><div><strong>Actual project drawings</strong><span>Revit model views · Client identification omitted</span></div><a href="/house-plans/work-samples.html">View work samples</a></figcaption></figure>',s,flags=re.S)
 gallery=figure('revit-perspectives','Revit model perspectives','Original Virginia Drafting title block retained; client identification removed.')+figure('residential-elevations','Annotated residential elevations','Original material notes, roof pitches and level markers.')+figure('dimensioned-floor-plan','Dimensioned floor plan','Room names, door tags, dimensions and working notes.')+figure('construction-details','Construction-detail sheet','Window, wall and trim details from a construction drawing set.')
 replacement='<section id="two" class="band"><div class="wrap"><div class="split"><h2>Drawings from actual projects</h2><a href="/house-plans/work-samples.html">Open all work samples</a></div><p class="about">A closer look at Revit model views, elevations, floor plans and construction details from project PDFs selected for the portfolio. These anonymized excerpts are separate from the concept plans above. The model-view sheet retains the Virginia Drafting title block.</p><div class="projects">'+gallery+'</div></div></section>'
 s=re.sub(r'<section id="two".*?</section>',replacement,s,flags=re.S)
 s=s.replace('<a href="#services">Services</a>','<a href="#services">Services</a><a href="/house-plans/work-samples.html">Work samples</a>') if '/house-plans/work-samples.html">Work samples</a>' not in s else s
 s=s.replace('See a CAD to Revit example','See Revit drawing samples')
 s=s.replace('</style>','.projects figcaption p{font-size:.94rem;line-height:1.5;color:var(--muted);margin-top:.35rem}.projects img{background:#fff;aspect-ratio:1.45}.plate .drawing{background:white;padding:1rem}.plate .drawing img{max-height:460px;object-fit:contain}</style>') if '.projects figcaption p{' not in s else s
 s=re.sub(r'(<meta[^>]+property="og:image"[^>]+content=")[^"]+',r'\g<1>https://virginiadrafting.com'+A+'revit-perspectives.jpg',s)
 home.write_text(s)
 # Collection pages are generated from this script after every sync.
 replacements={'/house-plans/heron-reach.webp':'/house-plans/heron-reach.svg','heron-reach.webp':'heron-reach.svg','/house-plans/attached-housing-duplex-concept.jpg':'/house-plans/attached-housing-duplex-layout.svg'}
 for name in ['heron-reach.html','shallow-lot-house-plans.html','narrow-lot-house-plans.html']:
  p=P/name
  if not p.exists():continue
  text=p.read_text()
  for old,new in replacements.items():text=text.replace(old,new)
  text=re.sub(r'(<img[^>]+src="[^"]+(?:heron-reach|duplex-layout)\.svg"[^>]*alt=")[^"]*',r'\g<1>Concept floor drawing for discussion. Not a photograph of a completed house.',text)
  p.write_text(text)
 # Keep the lot collection generator from reintroducing staged renderings.
 p=Path('scripts/lot_collections.py');s=p.read_text().replace('heron-reach.webp','heron-reach.svg').replace('attached-housing-duplex-concept.jpg','attached-housing-duplex-layout.svg');p.write_text(s)
 # Use approved documents for the remaining overview and lot-page marketing images.
 for name in ["heron-reach.html", "shallow-lot-house-plans.html", "narrow-lot-house-plans.html"]:
     path = P / name
     if not path.exists():
         continue
     page = path.read_text()
     if name == "heron-reach.html":
         replacement = ('<figure class="hero-image"><img src="/house-plans/work-samples-revit-perspectives.jpg" '
                        'alt="Actual Revit perspectives from a separate approved client project">'
                        '<figcaption>Actual drafting example <span>Separate client project</span></figcaption></figure>')
         page = re.sub(r'<figure class="hero-image">.*?</figure>', replacement, page, count=1, flags=re.S)
     elif 'id="approved-drawing-example"' not in page:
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
