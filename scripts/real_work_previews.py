"""Keep public marketing previews grounded in actual project artifacts."""
from pathlib import Path
import re
P=Path('house-plans');A='/house-plans/work-samples-'

def figure(stem,title,copy):
 return f'<figure><a href="{A}{stem}.jpg" data-enlarge aria-label="Enlarge {title}"><img src="{A}{stem}.jpg" loading="lazy" width="640" height="430" alt="{title}. Anonymized actual project excerpt."></a><figcaption><strong>{title}</strong><p>{copy}</p></figcaption></figure>'

def update():
 home=Path('index.html');s=home.read_text()
 s=re.sub(r'<figure class="plate">.*?</figure>',f'<figure class="plate"><a class="drawing" href="/house-plans/work-samples.html" aria-label="Open actual project drawing samples"><img src="{A}working-elevation.jpg" width="1600" height="1132" alt="Actual Revit working elevation with original line weights, dimensions and material notes. Client title block omitted."></a><figcaption><div><strong>Actual project drawings</strong><span>Revit working sheet · Client identification omitted</span></div><a href="/house-plans/work-samples.html">View work samples</a></figcaption></figure>',s,flags=re.S)
 gallery=figure('working-elevation','Revit elevation working sheet','Original dimensions, level markers and material notes.')+figure('redline-elevation','Hand-marked elevation review','Original handwritten comments from a client review.')+figure('dimensioned-plan','Dimensioned floor plan','Room names, door tags, dimensions and working notes.')+figure('construction-detail','Construction-detail sheet','A foundation-detail excerpt from a Revit working set.')
 replacement='<section id="two" class="band"><div class="wrap"><div class="split"><h2>Drawings from actual projects</h2><a href="/house-plans/work-samples.html">Open all work samples</a></div><p class="about">A closer look at the drawing work: Revit sheets, construction details and handwritten review notes. These are anonymized client-project excerpts, separate from the concept plans above. Client title blocks and identifying details are omitted.</p><div class="projects">'+gallery+'</div></div></section>'
 s=re.sub(r'<section id="two".*?</section>',replacement,s,flags=re.S)
 s=s.replace('<a href="#services">Services</a>','<a href="#services">Services</a><a href="/house-plans/work-samples.html">Work samples</a>') if '/house-plans/work-samples.html">Work samples</a>' not in s else s
 s=s.replace('See a CAD to Revit example','See Revit drawing samples')
 s=s.replace('</style>','.projects figcaption p{font-size:.94rem;line-height:1.5;color:var(--muted);margin-top:.35rem}.projects img{background:#fff;aspect-ratio:1.45}.plate .drawing{background:white;padding:1rem}.plate .drawing img{max-height:460px;object-fit:contain}</style>') if '.projects figcaption p{' not in s else s
 s=re.sub(r'(<meta[^>]+property="og:image"[^>]+content=")[^"]+',r'\g<1>https://virginiadrafting.com'+A+'working-elevation.jpg',s)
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
 print('Applied actual-work previews to homepage and concept collections')

if __name__=='__main__':update()
