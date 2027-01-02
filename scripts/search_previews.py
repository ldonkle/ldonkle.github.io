"""Finish the public pages after each plan sync. Originals stay available to viewers."""
from pathlib import Path
from xml.etree import ElementTree as ET
from html import unescape
import hashlib
import json
import re

ROOT = 'https://virginiadrafting.com/'
PLANS = Path('house-plans')
CACHE = PLANS / 'previews'
BRAND = 'Virginia Drafting & Detailing'
REDIRECT = """<script>if(location.protocol==='http:' && /^(www\\.)?virginiadrafting\\.com$/.test(location.hostname)) location.replace('https://virginiadrafting.com'+location.pathname+location.search+location.hash);</script>"""
SIZES = '(max-width: 800px) 92vw, 760px'


def previews(source):
    # A changed drawing can never reuse an outdated preview.
    digest = hashlib.sha256(source.read_bytes()).hexdigest()[:16]
    variants = []
    for width in (360, 960):
        file = CACHE / f'{digest}-{width}.webp'
        if not file.exists():
            try:
                from PIL import Image, ImageOps
            except ImportError:
                # A minimal CI runner can always publish the original image.
                break
            with Image.open(source) as original:
                if original.width <= width:
                    break
                image = ImageOps.exif_transpose(original)
                image.thumbnail((width, image.height), Image.Resampling.LANCZOS)
                image.save(file, quality=88, method=5)
        variants.append(f'/{file.as_posix()} {width}w')
    return ', '.join(variants)


def metadata(path, page):
    if path == Path('index.html'):
        return [
            {'@type':'WebSite','url':ROOT,'name':BRAND,'publisher':{'@id':ROOT+'#business'}},
            {'@type':'Organization','@id':ROOT+'#business','name':BRAND,
             'legalName':BRAND+' LLC','url':ROOT,'logo':ROOT+'house-plans/mark.svg',
             'address':{'@type':'PostalAddress','addressLocality':'Chesapeake',
                        'addressRegion':'VA','addressCountry':'US'},
             'areaServed':['Hampton Roads, Virginia','Virginia','United States']}
        ]
    if 'name="robots" content="noindex' in page or 'Plan moved' in page:
        return []
    items = [('Home', ROOT)]
    title = unescape(re.search(r'<title>(.*?)</title>',page,re.S)[1]).split(' | ')[0]
    if 'id="plan-config"' in page:
        items.append(('House plans',ROOT+'house-plans/'))
    items.append((title,ROOT+('house-plans/' if path.name=='index.html' else path.as_posix())))
    return [{'@type':'BreadcrumbList','itemListElement':[
        {'@type':'ListItem','position':i,'name':name,'item':url}
        for i,(name,url) in enumerate(items,1)]}]


def finish(path, images):
    page = path.read_text()
    page = re.sub(r'<!-- search:start -->.*?<!-- search:end -->\n?', '', page, flags=re.S)
    # Legacy plan stubs already redirect straight to the current HTTPS URL.
    if '<meta http-equiv="refresh" content="0; url=' in page:
        return
    head = [REDIRECT]
    graph = metadata(path,page)
    if graph:
        head.append('<script defer src="/house-plans/ad-measurement.js?v=1"></script>')
        schema = json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False)
        head.append('<script type="application/ld+json">'+schema.replace('<',r'\u003c')+'</script>')
    if path == Path('index.html'):
        head.append('<meta property="og:site_name" content="Virginia Drafting &amp; Detailing">')
    if 'id="plan-config"' in page or path.name=='work-samples.html':
        used = {key:value for key,value in images.items() if key in page}
        head.append('<script>window.drawingPreviews='+json.dumps(used)+'</script>')
    page = page.replace('</head>', '<!-- search:start -->'+'\n'.join(head)+'<!-- search:end -->\n</head>',1)

    def responsive(match):
        tag = re.sub(r' sizes="[^"]+" srcset="/house-plans/previews/[^"]+"','',match[0])
        src = re.search(r' src="([^"?]+)',tag)
        if not src or src[1] not in images or 'id="preview-drawing"' in tag:
            return tag
        sizes = '135px' if 'fetchpriority="low"' in tag else SIZES
        return tag.replace('<img ',f'<img sizes="{sizes}" srcset="{images[src[1]]}" ',1)

    page = re.sub(r'<img\s[^>]+>',responsive,page)
    page = page.replace('site.js?v=fit2"', 'site.js?v=previews1"')
    if path.name=='work-samples.html' and 'if(!enlarged && preview)' not in page:
        page = page.replace(' img.src=url;',f""" const preview=window.drawingPreviews[url.split('?')[0]];
 if(!enlarged && preview){{img.sizes='{SIZES}';img.srcset=preview;}}
 img.src=url;""")
    path.write_text(page)


def update():
    CACHE.mkdir(exist_ok=True)
    images = {}
    for file in sorted(PLANS.glob('*.jpg')):
        if file.name.endswith('-street.jpg') or file.name.startswith('work-samples-'):
            variants = previews(file)
            if variants:
                images['/'+file.as_posix()] = variants
    for path in [Path('index.html'), *PLANS.glob('*.html')]:
        finish(path,images)
    js = PLANS/'site.js'
    code = js.read_text()
    if 'window.drawingPreviews' not in code:
        code = code.replace('  image.src = drawingSource(key);',f"""  const url = drawingSource(key);
  const preview = window.drawingPreviews?.[url.split('?')[0]];
  if (id !== 'viewer-image' && preview) {{
    image.sizes = '{SIZES}';
    image.srcset = preview;
  }} else {{
    image.removeAttribute('srcset');
  }}
  image.src = url;""")
        js.write_text(code)
    sitemap = ET.parse('sitemap.xml')
    root = sitemap.getroot()
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', ns)
    for entry in list(root):
        url = entry.findtext('{'+ns+'}loc')
        if url and url.startswith(ROOT+'house-plans/') and url.endswith('.html'):
            file = PLANS / url.rsplit('/',1)[1]
            if file.exists() and 'Plan moved' in file.read_text():
                root.remove(entry)
    ET.indent(sitemap)
    sitemap.write('sitemap.xml',encoding='utf-8',xml_declaration=True)


if __name__ == '__main__':
    update()
    # This is the final public generator. Include links on the service and guide pages too.
    import runpy
    runpy.run_path('scripts/inquiry_routes.py', run_name='__main__')
