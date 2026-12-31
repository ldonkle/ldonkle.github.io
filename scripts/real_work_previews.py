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
.work-film{display:grid;grid-template-columns:minmax(0,1.58fr) minmax(260px,1fr);align-items:center;gap:clamp(22px,4vw,66px);margin:1.75rem 0 2rem;padding-bottom:2rem;border-bottom:1px solid var(--rule)}
.work-film video{display:block;width:100%;height:auto;aspect-ratio:16/9;background:#233a33}
.work-film h3{color:var(--pine);margin:0 0 .65rem;font:normal clamp(1.75rem,2.6vw,2.6rem)/1.15 Georgia,serif;letter-spacing:-.04em}
.work-film p,.work-film small{max-width:43ch;color:var(--muted);line-height:1.58}
.work-film small{display:block;margin:.9rem 0 1.15rem;font-size:.85rem}
.work-film a{font-size:.96rem;font-weight:550;text-underline-offset:4px;color:var(--pine)}
.work-film .sample-movie{position:relative;background:#233a33;isolation:isolate;aspect-ratio:16/9;min-width:0}
.sample-movie button:not([hidden]){position:absolute;inset:0;display:grid;place-items:center;padding:0;cursor:pointer;background:rgba(19,32,25,.045);border:0;width:100%;height:100%}
.sample-movie button:focus-visible{outline-offset:-4px}
.sample-movie button svg{display:block;width:clamp(57px,5.5vw,78px);height:auto;filter:drop-shadow(0 3px 14px #0b140f45)}
.sample-movie button circle{fill:rgba(24,57,47,.94);stroke:#fff;stroke-width:1.6}
.sample-movie button path{fill:#fff}
.sample-movie button:hover circle{fill:#285949}
@media(max-width:740px){.work-film{grid-template-columns:minmax(0,1fr);gap:1rem;margin-top:1.25rem}.work-film>div:last-child{display:contents}.work-film h3{grid-row:1;margin:0}.work-film .sample-movie{grid-row:2}.work-film small{margin:0}.work-film p{max-width:65ch}}

</style>'''


def figure(slug, stem, width, height, alt, title, copy):
    art = f'<img src="{A}{stem}.jpg" loading="lazy" width="{width}" height="{height}" alt="{alt}">'
    return (f'<a href="{SAMPLES}#{slug}"><figure><span class="sample-art">{art}</span>'
            f'<figcaption><strong>{title}</strong><p>{copy}</p></figcaption></figure></a>')


def asset_url(name):
    from hashlib import sha256
    path = P / ('work-samples-' + name)
    if not path.exists():
        return ''
    return A + name + '?v=' + sha256(path.read_bytes()).hexdigest()[:12]

film = asset_url('tour.mp4')
cover = asset_url('tour-poster.jpg')
DEMO = (
    '<div class="work-film">'
    '<div class="sample-movie">'
    f'<video muted playsinline controls preload="none" aria-label="Furnished walkthrough from the foyer to the great room, kitchen and dining area" width="1920" height="1080" poster="{cover}" src="{film}" id="home-video"></video>'
    '<button aria-label="Play the 25-second walkthrough" aria-controls="home-video" type="button" hidden><svg aria-hidden="true" viewBox="0 0 72 72"><circle cx="36" cy="36" r="34"/><path d="M29 22 51 36 29 50Z"/></svg></button></div>'
    '<div><h3>3D walkthrough</h3>'
    '<p>See how the great room, kitchen and dining area fit together. Ask me to include a walkthrough when I quote your drawings.</p>'
    '<small>25 seconds &middot; Illustrative finishes and furniture</small>'
    f'<a href="{SAMPLES}#walkthrough">Watch by room</a></div></div>'
    + "<script>(()=>{\n const video=document.getElementById('home-video');\n if(!video||!video.canPlayType('video/mp4'))return;\n const play=video.nextElementSibling;\n play.hidden=false;\n video.controls=false;\n play.addEventListener('click',()=>{\n  const focus=document.activeElement===play;\n  play.hidden=true;\n  video.controls=true;\n  if(focus)video.focus({preventScroll:true});\n  const result=video.play();\n  if(result)result.catch(()=>{video.controls=true});\n });\n video.addEventListener('error',()=>{play.hidden=true;video.controls=true});\n if('IntersectionObserver' in window)new IntersectionObserver(rows=>{\n  if(!rows[0].isIntersecting&&!video.paused&&!document.fullscreenElement&&!document.pictureInPictureElement)video.pause();\n }).observe(video);\n})();\n</script>"
) if film and cover else ''

GALLERY = (
    '<section id="two" class="band"><div class="wrap"><div class="split"><h2>Work samples</h2>'
    f'<a href="{SAMPLES}#gallery">View all nine drawings</a></div>'
    + DEMO
    + '<p class="about">The walkthrough and drawings show different homes. Select a sample to enlarge it.</p>'
    '<div class="projects">'
    + figure('floor-plan', 'first-floor', 4080, 4655, 'First floor with wall dimensions, window sizes and ceiling heights.', 'Dimensioned floor plan', 'Wall dimensions and window sizes.')
    + figure('gable', 'gable', 3399, 1259, 'A two-story home with a stone base, three dormers and contrasting siding.', 'Gabled front', 'Dormers above a covered entry.')
    + figure('detail', 'cornices', 3149, 1565, 'Two roof edges with different overhangs and trim profiles.', 'Cornice sections', 'Fascia, soffit and siding at the eaves.')
    + figure('elevation', 'cottagefront', 3440, 1986, 'Front elevation with material notes and roof pitches.', 'Stone porch', 'Stone arches and cedar trim.')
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
