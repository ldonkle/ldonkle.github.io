"""Apply the source tag helper after the public site generates its service and guide pages."""
import re
from pathlib import Path

SCRIPT = '<script defer src="/house-plans/ad-source.js?v=2"></script>'
TAG = re.compile(r'<script\b[^>]*\bsrc=["\']/house-plans/ad-source\.js(?:\?[^"\']*)?["\'][^>]*></script>',re.I)
def add_source(page):
    found = list(TAG.finditer(page))
    if len(found)>1:
        raise ValueError("Multiple inquiry routing scripts")
    if found:
        return page
    estimate = re.search(r'<script\b[^>]*\bsrc=["\']/house-plans/estimate\.js(?:\?[^"\']*)?["\'][^>]*>',page,re.I)
    if estimate:
        return page[:estimate.start()]+SCRIPT+'\n'+page[estimate.start():]
    if '</head>' not in page:
        raise ValueError("No head for inquiry script")
    # Insert before the parts of the head replaced by the next scheduled run.
    marker = next(key for key in ('<style id="work-sample-previews">','<!-- search:start -->','</head>') if key in page)
    return page.replace(marker,SCRIPT+'\n'+marker,1)

BUILDER_HELP = """<aside class="builder-note" aria-labelledby="builder-help">
<div><h3 id="builder-help">Drafting support for home builders</h3>
<p>Send me one plan and a set of redlines. I can work in your Revit template, keep your master plans up to date and handle changes for individual lots.</p></div>
<ul>
<li><a href="/house-plans/builder-drafting-services.html#master-plans">Get help with a drafting backlog</a></li>
<li><a href="/house-plans/builder-drafting-services.html#finish-drawings">Finish a set from a PDF or Revit file</a></li>
<li><a href="/house-plans/builder-drafting-services.html#production-plans">Develop a plan for repeat builds</a></li>
</ul></aside>"""
CALLBACK = '<a class="action secondary" href="/house-plans/request-estimate.html?callback=1">Request a call</a>'

def builder_links(root,folder):
    # Do not emit unsupported links during a staggered rollout or a rollback.
    landing = (folder/'builder-drafting-services.html').read_text('utf8')
    form = (folder/'request-estimate.html').read_text('utf8')
    home = root/'index.html'
    html = home.read_text('utf8')
    html = re.sub(r'<aside class="builder-note".*?</aside>\n?', '', html, flags=re.S)
    html = html.replace(CALLBACK,'')
    if all('id="'+key+'"' in landing for key in ('master-plans','finish-drawings','production-plans')):
        marker = '<section id="services"'
        start = html.index(marker)
        pos = html.index('</div></section>',start)
        html = html[:pos]+BUILDER_HELP+'\n'+html[pos:]
    if 'id="callback"' in form:
        link = '<a class="action primary" href="/house-plans/request-estimate.html">Request an estimate</a>'
        start = html.index('<section id="three"')
        html = html[:start]+html[start:].replace(link,link+CALLBACK,1)
    home.write_text(html, encoding='utf8')

def apply(root=Path('.')):
    folder=root/'house-plans'
    if not (folder/'ad-source.js').is_file():
        raise ValueError("Ad route script is missing from collection")
    builder_links(root,folder)
    for page in (root/'index.html', root/'404.html', *sorted(folder.glob('*.html'))):
        if not page.is_file(): continue
        html=page.read_text('utf8')
        if not any(x in html for x in ('request-estimate.html','mailto:virginiadrafting@gmail.com','id="estimate-request"','mobile-nav.js')):
            continue
        tagged=add_source(html)
        if page.name=='request-estimate.html' and tagged.index('ad-source.js')>tagged.index('/house-plans/estimate.js'):
            raise ValueError("Load inquiry routing before estimate.js")
        if tagged!=html:
            page.write_text(tagged, encoding='utf8')

if __name__=='__main__':
    apply()
