const plan = JSON.parse(document.getElementById('plan-config').textContent);
const drawings = plan.drawings;
function drawingSource(key) {
  return drawings[key].src || '/house-plans/' + key + '.svg';
}
const el = (id) => document.getElementById(id);
function select(group, key) {
  document.querySelectorAll('[data-' + group + ']').forEach(button => {
    button.setAttribute('aria-pressed', String(button.dataset[group] === key));
  });
}
function updateDrawing(id, key) {
  const image = el(id);
  const url = drawingSource(key);
  const preview = window.drawingPreviews?.[url.split('?')[0]];
  if (id !== 'viewer-image' && preview) {
    image.sizes = '(max-width: 800px) 92vw, 760px';
    image.srcset = preview;
  } else {
    image.removeAttribute('srcset');
  }
  image.src = url;
  image.alt = drawings[key].alt;
}
function updateViewButtons(ids, key) {
  ids.forEach(id => {
    const button = el(id);
    button.dataset.view = key;
    button.setAttribute('aria-label', 'Enlarge ' + drawings[key].title.toLowerCase());
  });
}
document.querySelectorAll('[data-hero]').forEach(button => {
  button.addEventListener('click', () => {
    const key = button.dataset.hero;
    select('hero', key);
    updateDrawing('hero-img', key);
    updateViewButtons(['hero-view', 'hero-expand'], key);
    el('hero-letter').textContent = drawings[key].letter;
    if (plan.alignedFloors?.[key]) {
      document.querySelector('[data-floor][aria-pressed="true"]').click();
    }
  });
});
document.querySelectorAll('[data-floor]').forEach(button => {
  button.addEventListener('click', () => {
    const floor = button.dataset.floor;
    const elevation = document.querySelector('[data-hero][aria-pressed="true"]')?.dataset.hero;
    const key = plan.alignedFloors?.[elevation]?.[floor] || floor;
    const data = drawings[key];
    select('floor', floor);
    updateDrawing('floor-img', key);
    updateViewButtons(['floor-view', 'floor-expand'], key);
    el('floor-heading').textContent = data.heading;
    el('plan-caption').textContent = data.title;
    el('floor-description').textContent = data.text;
    el('floor-area').textContent = data.area;
    const areaRow = el('floor-area').parentElement;
    const rows = data.metrics.map(([label, value]) => {
      const row = document.createElement('div');
      const term = document.createElement('dt');
      const detail = document.createElement('dd');
      term.textContent = label;
      detail.textContent = value;
      row.append(term, detail);
      return row;
    });
    areaRow.parentElement.replaceChildren(areaRow, ...rows);
  });
});
const dialog = el('viewer');
const stage = dialog.querySelector('.viewer-stage');
function setZoom(enabled) {
  if (enabled) {
    const image = el('viewer-image');
    const ratio = image.naturalWidth && image.naturalHeight ? image.naturalWidth / image.naturalHeight : 1;
    const fittedWidth = Math.min(stage.clientWidth, stage.clientHeight * ratio);
    stage.style.setProperty('--zoom-width', Math.max(stage.clientWidth + 1, fittedWidth * 2, 1050) + 'px');
  }
  stage.classList.toggle('zoom', enabled);
  el('viewer-zoom').textContent = enabled ? 'Fit to screen' : 'Zoom in';
  el('viewer-zoom').setAttribute('aria-pressed', String(enabled));
  stage.scrollTo(0, 0);
}
document.querySelectorAll('[data-view]').forEach(button => {
  button.addEventListener('click', () => {
    const key = button.dataset.view;
    if (typeof dialog.showModal !== 'function') {
      window.location.assign(drawingSource(key));
      return;
    }
    updateDrawing('viewer-image', key);
    el('viewer-title').textContent = drawings[key].title;
    setZoom(false);
    dialog.showModal();
    document.body.classList.add('modal-open');
    el('viewer-close').focus();
  });
});
el('viewer-zoom').addEventListener('click', () => setZoom(!stage.classList.contains('zoom')));
el('viewer-close').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
dialog.addEventListener('close', () => document.body.classList.remove('modal-open'));

const fitWidth = el('fit-width');
const fitDepth = el('fit-depth');
const fitResult = el('fit-result');
const estimateLinks = document.querySelectorAll('[data-estimate-link]');
const entered = new Set();
const formatFeet = new Intl.NumberFormat('en-US', { maximumFractionDigits: 3 });
function measurement(value) {
  return value > 0 && value < 0.001 ? 'less than 0.001′' : formatFeet.format(value) + '′';
}
function axisFit(available, required, axis) {
  const spare = available - required;
  if (spare === 0) return 'The ' + axis + ' is an exact match.';
  if (spare < 0) return 'Needs ' + measurement(-spare) + ' more ' + axis + '.';
  return measurement(spare) + ' of ' + axis + ' remains overall.';
}
function checkEnvelope() {
  const width = fitWidth.valueAsNumber;
  const depth = fitDepth.valueAsNumber;
  const valid = [width, depth].every(value => Number.isFinite(value) && value >= 0.01 && value <= 100000);
  const fits = valid && width >= plan.width && depth >= plan.depth;
  const invalid = [fitWidth, fitDepth].some(input => !input.validity.valid);
  const heading = !valid ? (invalid ? 'Check your measurements' : 'Enter your available width and depth') :
    fits ? 'The house fits within those dimensions' : 'The house needs more room';
  const detail = valid ? axisFit(width, plan.width, 'width') + ' ' + axisFit(depth, plan.depth, 'depth') : invalid ? 'Use positive measurements in feet.' : 'I’ll compare the size of the house with the space you have.';
  fitResult.dataset.status = valid && !fits ? 'short' : 'neutral';
  fitResult.querySelector('strong').textContent = heading;
  fitResult.querySelector('span').textContent = detail;
  for (const link of estimateLinks) {
    const url = new URL(link.getAttribute('href'), location.protocol === 'file:' ? 'https://virginiadrafting.com/house-plans/' : location.origin);
    for (const [axis, value] of [['width', width], ['depth', depth]]) {
      if (entered.has(axis) && value >= 0.01 && value <= 100000) url.searchParams.set(axis, String(value));
      else url.searchParams.delete(axis);
    }
    link.href = url.href;
  }
}
if (fitWidth && fitDepth) {
  const search = new URLSearchParams(location.search);
  for (const [key, input] of [['width',fitWidth], ['depth',fitDepth]]) {
    const value = Number(search.get(key));
    input.value = Number.isFinite(value) && value >= 0.01 && value <= 100000 ? String(value) : '';
    if (input.value) entered.add(key);
    input.addEventListener('input', () => {
      entered.add(key);
      checkEnvelope();
    });
  }
  checkEnvelope();
}
