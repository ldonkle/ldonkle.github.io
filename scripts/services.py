"""Apply local service copy after the collection refresh and before SEO previews."""
from pathlib import Path
import re
from xml.etree import ElementTree as ET

P = Path('house-plans')
BASE = 'https://virginiadrafting.com/house-plans/'
CUSTOM = 'custom-house-plans'
MODIFY = 'house-plan-modifications'


def metadata(html, title, description):
    title += ' | Virginia Drafting &amp; Detailing'
    html = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', html)
    for field, value in [('description',description), ('og:description',description), ('og:title',title)]:
        html = re.sub(r'(<meta (?:name|property)="'+field+r'" content=")[^"]*',lambda m:m[1]+value,html)
    return html


def service(template, slug, name, description, summary, option, art, anchor, width, height, alt, caption):
    # Share the current residential page header, styles, portrait and footer.
    head = template.split('<section class="introduction"')[0]
    head = re.sub(r'<!-- search:start -->.*?<!-- search:end -->\n?', '', head, flags=re.S)
    head = metadata(head, name, description).replace('residential-drafting.html',slug+'.html')
    image = '/house-plans/work-samples-'+art+'.jpg'
    head = head.replace('/house-plans/work-samples-gable.jpg',image)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*',lambda m:m[1]+alt,head)
    estimate = '/house-plans/request-estimate.html?plan='+option
    head = head.replace('request-estimate.html"', 'request-estimate.html?plan='+option+'"')
    gallery = '/house-plans/work-samples.html#'+anchor
    hero = f'''<section class="introduction" aria-labelledby="intro-title">
<div><p class="kicker"><i></i>Virginia and nationwide</p>
<h1 id="intro-title">{name}</h1>
<p class="summary">{summary}</p>
<div class="links"><a class="studio-action" href="{estimate}">Get a free estimate</a><a class="text-link" href="#how-it-works">How it works</a></div></div>
<figure class="drawing-sheet"><a href="{gallery}"><img src="{image}" width="{width}" height="{height}" fetchpriority="high" alt="{alt}"></a>
<figcaption><span>{caption}</span><a class="text-link" href="{gallery}">View the drawing</a></figcaption></figure>
</section>
'''
    body = Path('scripts/services',slug+'.html').read_text()
    signature = next(line for line in template.splitlines() if line.startswith('<div class="signature">'))
    body = body.replace('SIGNATURE',signature).replace('ESTIMATE',estimate)
    footer = template[template.index('</main>'):]
    (P/(slug+'.html')).write_text(head+hero+body+footer)


def update():
    home = Path('index.html')
    page = home.read_text()
    for key, label, slug, text in [
        ('custom-house-plan','Send me your ideas',CUSTOM,'Explore custom house plans'),
        ('existing-plan-revision','Send me your changes',MODIFY,'See how plan modifications work')]:
        old = f'<a href="/house-plans/request-estimate.html?plan={key}">{label}</a>'
        if old in page and f'href="/house-plans/{slug}.html"' not in page:
            page = page.replace(old, f'<a href="/house-plans/{slug}.html">{text}</a><br>'+old)
    home.write_text(page)
    catalog = P/'index.html'
    catalog.write_text(catalog.read_text().replace('request-estimate.html?plan=custom-house-plan">draw a custom house plan from scratch','custom-house-plans.html">draw a custom house plan from scratch'))

    res = P/'residential-drafting.html'
    page = metadata(res.read_text(),'Residential Drafting Services in Virginia',
        'Based in Chesapeake, I draw floor plans, elevations and construction details for homeowners and builders in Hampton Roads, across Virginia and nationwide.')
    page = re.sub(r'<p class="summary">.*?</p>', '''<p class="summary">I’m Luke Donkle, a residential draftsman in Chesapeake, Virginia. I draw house plans for homeowners and builders in Hampton Roads, across Virginia and nationwide. We can review your sketch, lot dimensions and marked-up drawings by phone and email.</p>''',page,count=1)
    page = page.replace('request-estimate.html?plan=custom-house-plan">Ask about a custom house plan','custom-house-plans.html">Start a custom house plan')
    page = page.replace('request-estimate.html?plan=existing-plan-revision">Request a plan revision','house-plan-modifications.html">Explore house plan modifications')
    res.write_text(page)
    service(page,CUSTOM,'Custom house plans',
            'Start with a sketch or a list of rooms. I draw custom house plans for lots in Virginia and nationwide. See my work and request a free estimate.',
            'I’m Luke Donkle. I draw custom house plans from Chesapeake, Virginia, working with you by phone and email. Send me a rough sketch or tell me how you’d like to live in the house. We can start with the room you use most.',
            'custom-house-plan','porch','perspective',2360,1458,
            'Revit perspective of a gabled farmhouse with a standing seam porch roof.','Front porch perspective')
    service(page,MODIFY,'House plan modifications',
            'Need to move a wall, widen a garage or change a front elevation? Get a free estimate for house plan revisions in Virginia or anywhere in the U.S.',
            'Show me what you want to change and what needs to stay put. I revise house plans for homeowners and builders from my home in Chesapeake, Virginia. We can go over your marked-up drawings by phone and email wherever you’re building.',
            'existing-plan-revision','cottagefront','elevation',3440,1986,
            'Front elevation showing stone porch arches, roof pitches and exterior finishes.','Front elevation')

    builder = P/'builder-drafting-services.html'
    # The new builder landing page carries its own reviewed copy and metadata.
    if 'builder-services.css' not in builder.read_text():
        page = metadata(builder.read_text(),'Drafting Services for Home Builders',
            'Revit drafting for home builders in Virginia and nationwide. Get lot-specific plans, alternate front elevations and updates to your base plans.')
        page = re.sub(r'<p class="services-lede">.*?</p>', '''<p class="services-lede">I draw and revise house plans in Revit for builders in Hampton Roads, across Virginia and nationwide. I can adapt a base plan for one lot, match your drawing standards or help with a series of homes.</p>''',page,count=1)
        page = page.replace('Is the change just for this lot or do you want it on the base plan too?', 'For a <a href="/house-plans/house-plan-modifications.html">lot-specific revision</a>, include the lot number. Flag any changes you want on the base plan for future builds.')
        page = page.replace('If you’re going to build it on several lots, I’d start with the tightest one.', 'For a <a href="/house-plans/custom-house-plans.html">custom house plan</a> you’ll build on several lots, I’d start with the tightest one. Send a sample sheet so I can match the way your crews read dimensions.')
        page = page.replace('I’ve been drawing house plans since 2006. I work with builders nationwide.', 'I’ve been drawing house plans since 2006. See how I show <a href="/house-plans/work-samples.html#floor-plan">floor plan dimensions</a> and <a href="/house-plans/work-samples.html#detail">construction details</a>.')
        builder.write_text(page)

    tree = ET.parse('sitemap.xml')
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    ET.register_namespace('',ns[1:-1])
    urls = {node.text for node in tree.iter(ns+'loc')}
    for slug in (CUSTOM,MODIFY):
        url = BASE+slug+'.html'
        if url not in urls:
            ET.SubElement(ET.SubElement(tree.getroot(),ns+'url'),ns+'loc').text = url
    tree.write('sitemap.xml',encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    update()
