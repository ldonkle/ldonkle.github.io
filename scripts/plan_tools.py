"""Connect planning resources to the current catalog after every builder export."""
from pathlib import Path
import json
import re
from xml.etree import ElementTree as ET

ROOT = Path('house-plans')
TOOLS = 'https://virginia-house-plans.crantastic4.chatgpt.site'
PUBLIC = 'https://virginiadrafting.com/house-plans/'
PAGES = ['about', 'one-story-house-plans', 'two-story-house-plans', 'first-floor-primary',
         'virginia-building-guides', 'chesapeake-building-guide', 'suffolk-building-guide',
         'virginia-beach-building-guide']


def insert(page, anchor, links):
    page = re.sub(r'<!-- tools:start -->.*?<!-- tools:end -->\n?', '', page, flags=re.S)
    if anchor not in page:
        raise ValueError('Missing plan navigation anchor: ' + anchor)
    return page.replace(anchor, '<!-- tools:start -->'+links+'<!-- tools:end -->\n'+anchor, 1)


def sync():
    catalog = ROOT/'index.html'
    links = f'''<section class="service-work" id="plan-tools">
<div class="section-heading"><h2>Plan your project</h2></div>
<p><a href="/house-plans/one-story-house-plans.html">One story</a> · <a href="/house-plans/two-story-house-plans.html">Two stories</a> · <a href="/house-plans/first-floor-primary.html">First-floor primary suites</a></p>
<p><a href="{TOOLS}/plans?tools=1">Filter and save plans</a> · <a href="{TOOLS}/saved">Saved plans</a> · <a href="{TOOLS}/lot-fit">Check lot fit</a> · <a href="{TOOLS}/cost-to-build">Estimate building costs</a> · <a href="{TOOLS}/design-studio">Design Studio</a></p>
<p><a href="/house-plans/virginia-building-guides.html">Virginia building guides</a> · <a href="/house-plans/about.html">About Luke Donkle</a></p>
</section>'''
    catalog.write_text(insert(catalog.read_text(), '<section class="inquiry-section"', links))
    data = {}
    for path in sorted(ROOT.glob('*.html')):
        page = path.read_text()
        match = re.search(r'id="plan-config">(.*?)</script>', page, re.S)
        if not match:
            continue
        plan = json.loads(match[1])
        slug = path.stem
        fronts = [{'key': e['key'], 'name': e['name'], 'area': int(str(e['area']).replace(',',''))}
                  for e in plan['exteriors']]
        data[slug] = {'width': plan['width'], 'depth': plan['depth'], 'fronts': fronts}
        extra = f' · <a href="{TOOLS}/design-studio">Explore Design Studio variations</a>' if slug=='fentress' else ''
        links = f'''<p class="plan-tools"><a data-cost-tool href="{TOOLS}/cost-to-build?plan={slug}">Estimate building costs</a> · <a href="{TOOLS}/plans?focus={slug}">Compare and save plans</a>{extra}</p>'''
        page = page.replace('exteriors.js?v=2"', 'exteriors.js?v=3"')
        path.write_text(insert(page, '<section class="brief">', links))
    if not data:
        raise ValueError('Missing plan data for calculators')
    (ROOT/'plan-data.json').write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n')
    script = ROOT/'exteriors.js'
    js = script.read_text()
    if '[data-cost-tool]' not in js:
        js = js.replace('for (const link of estimateLinks) {', '''for (const link of [...estimateLinks, ...document.querySelectorAll('[data-cost-tool]')]) {''')
    script.write_text(js)
    sitemap = ET.parse('sitemap.xml')
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    ET.register_namespace('',ns[1:-1])
    urls = {node.text for node in sitemap.iter(ns+'loc')}
    for slug in PAGES:
        url = PUBLIC+slug+'.html'
        if url not in (ROOT/(slug+'.html')).read_text():
            raise ValueError('Missing plan guide or canonical: '+slug)
        if url not in urls:
            ET.SubElement(ET.SubElement(sitemap.getroot(),ns+'url'),ns+'loc').text = url
    sitemap.write('sitemap.xml',encoding='utf-8',xml_declaration=True)


if __name__ == '__main__':
    sync()
