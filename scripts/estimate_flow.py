"""Apply the public estimate flow to the synced pages without changing the intake API."""
from pathlib import Path
import re

P = Path('house-plans')
FORM = '/house-plans/request-estimate.html'
EMAIL = 'virginiadrafting@gmail.com'
BUILDER = FORM + '?plan=builder-drafting'

# The receiver already recognizes "General builder inquiry". Keep this submitted
# value even when changing the wording around it or the public URL key.
BUILDER_OPTION = '''<option data-key="builder-drafting" data-legacy="general-builder-inquiry" data-message-hint="When do you need the first set? Include the number of lots, plans or fronts and the file formats you need, if you know them.">General builder inquiry</option>'''

FILE_FIELD = f'''      <div class="estimate-field" id="project-files">
        <label for="link"><b data-townhome-copy="Link to a survey, plat or folder">Link to a PDF, DWG or folder</b> <span>(optional)</span></label>
        <input type="url" id="link" name="link" inputmode="url" pattern="https?://.+" placeholder="https://…" aria-describedby="link-hint" maxlength="2048" autocomplete="off" spellcheck="false" autocapitalize="none">
        <p id="link-hint" class="estimate-hint">Paste a share link from Google Drive, Dropbox or OneDrive. Give <a href="mailto:{EMAIL}?subject=Drafting%20project%20files">{EMAIL}</a> viewing access or email me your files later.</p>
      </div>
'''


def estimate_form():
    path = P / 'request-estimate.html'
    html = path.read_text()
    if 'data-key="builder-drafting"' not in html:
        html = html.replace('data-key="general" data-legacy="general-builder-inquiry"', 'data-key="general"')
        html = html.replace('<optgroup label="Drafting services">',
                            '<optgroup label="Drafting services">\n            ' + BUILDER_OPTION, 1)
    # Show the sharing field even without JS. Keep optional lot dimensions collapsed.
    if 'id="project-files"' not in html:
        html = re.sub(r' *<div class="estimate-field">\s*<label for="link">.*?</div>\n', '', html, count=1, flags=re.S)
        marker = '      <fieldset class="sketch-field"'
        html = html.replace(marker, FILE_FIELD + marker, 1)
    html = html.replace('Lot dimensions or a plan link', 'Buildable lot dimensions')
    html = html.replace('You don’t need a finished plan. Tell me what you have in mind and I’ll email you back within 1–2 business days.',
                        'Start with a short description and your email. Files can come later. I’ll reply within 1–2 business days.')
    html = html.replace('Where are you building? A short list of rooms and a rough idea of the size are enough to get started.',
                        'Where are you building? Tell me what you’d like me to draw or change. A few sentences are enough.')
    html = html.replace('Photo of your sketch', 'Photo of a sketch or plan')
    html = html.replace('A rough sketch is fine. You can add one photo up to 25 MB.', 'Add one photo up to 25 MB.')
    html = re.sub(r'estimate\.js\?v=[45]"', 'estimate.js?v=6"', html)
    if html.count('id="link"') != 1 or html.count('data-key="builder-drafting"') != 1:
        raise ValueError('Check the refreshed file field and builder option before publishing')
    path.write_text(html)
    js = P / 'estimate.js'
    code = js.read_text().replace('line("Link to a plan or sketch",', 'line("Shared file or folder",')
    # Count a lead only after the endpoint confirms the estimate and any photo.
    # Never pass the request number, project details or contact fields to Meta.
    hook = '        try { window.dispatchEvent(new Event("vdd:estimate-accepted")); } catch {}'
    redirect = '        location.assign(receipt.href);'
    if hook not in code:
        checks = ['if (reply.ok)', 'Missing confirmation', 'Missing photo confirmation', redirect]
        positions = [code.find(s) for s in checks]
        if min(positions) < 0 or positions != sorted(positions) or code.count(redirect) != 1:
            raise ValueError('Review the changed estimate confirmation flow before adding measurement')
        code = code.replace(redirect, hook + '\n' + redirect)
    js.write_text(code)

    # Keep the request number in the follow-up subject. Never add customer details.
    receipt = P / 'estimate-received.html'
    html = receipt.read_text().replace('receipt.js?v=4"', 'receipt.js?v=5"')
    if 'id="send-files"' not in html:
        html = html.replace('<p id="reference"></p>', f'''<p id="reference"></p>
    <p>Have a PDF, DWG or folder link to send? <a class="text-link" id="send-files" href="mailto:{EMAIL}">Email me your files</a> and include your request number.</p>
    ''')
    receipt.write_text(html)
    js = P / 'receipt.js'
    code = js.read_text()
    if 'getElementById("send-files")' not in code:
        code = code.replace('  document.getElementById("reference").textContent', '''  const files = document.getElementById("send-files");
  if (files) files.href = "mailto:virginiadrafting@gmail.com?subject=" + encodeURIComponent("Project files for " + ref);
  document.getElementById("reference").textContent''')
        js.write_text(code)


def service_links():
    catalog = P / 'index.html'
    html = catalog.read_text()
    if 'class="home-actions"' in html and 'Get a free estimate' not in html:
        html = html.replace('Compare house plans</a>', f'Compare house plans</a><a class="text-link" href="{FORM}">Get a free estimate</a>',1)
    catalog.write_text(html)

    notes = {
        'custom-house-plans': 'I’ll reply within 1–2 business days. We’ll go over the drawings, my fee and when I can start.',
        'house-plan-modifications': 'I’ll reply within 1–2 business days. You can share a PDF link now or email the plan later.',
        'residential-drafting': 'I’ll reply within 1–2 business days. We’ll go over what your builder needs, my fee and when I can start.',
        'builder-drafting-services': 'I’ll reply within 1–2 business days. A short description and a target date are enough to start.',
        'cad-to-revit-for-builders': 'Share a link to your DWG and PDF or email them later. I’ll reply within 1–2 business days.',
        'alternate-front-elevations': 'I’ll reply within 1–2 business days. You can send the base plan later.',
    }
    for slug, note in notes.items():
        path = P / (slug + '.html')
        html = path.read_text()
        if slug == 'builder-drafting-services':
            html = html.replace(f'href="{FORM}"', f'href="{BUILDER}"')
            html = html.replace('You can email me a PDF or include a link in the form.',
                                'You can share a link to a PDF, DWG or project folder in the form, or email me later.')
        if 'class="estimate-note"' not in html:
            copy = f'<p class="estimate-note" style="color:var(--muted);font-size:.92rem;line-height:1.5;margin-top:.85rem;max-width:48ch">{note}</p>'
            if slug == 'builder-drafting-services':
                copy += '''<div class="home-actions" style="margin-top:1rem"><a class="text-link" href="/house-plans/cad-to-revit-for-builders.html">CAD to Revit</a><a class="text-link" href="/house-plans/alternate-front-elevations.html">Alternate front elevations</a></div>'''
            # Keep the note outside the flex row of action links.
            anchor = 'How it works</a></div>' if 'class="introduction"' in html else 'Get a free estimate</a>'
            html = html.replace(anchor, anchor + copy, 1)
        path.write_text(html)


if __name__ == '__main__':
    estimate_form()
    service_links()
