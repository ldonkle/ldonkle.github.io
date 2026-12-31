function calculateEnvelope(lot, footprint) {
  const values = [lot.width, lot.depth, lot.left, lot.right, lot.front, lot.rear];
  if (!values.every(Number.isFinite) || lot.width <= 0 || lot.depth <= 0 ||
      values.some(value => value < 0)) return null;
  const width = lot.width - lot.left - lot.right;
  const depth = lot.depth - lot.front - lot.rear;
  if (width <= 0 || depth <= 0) return { width, depth, empty: true };
  return { width, depth, across: width - footprint.width, behind: depth - footprint.depth };
}

function drawEnvelope(svg, lot, plan, result) {
  const ns = 'http://www.w3.org/2000/svg';
  const layer = svg.querySelector('[data-layer]');
  layer.replaceChildren();
  function rectangle(x, y, width, height, cssClass) {
    const shape = document.createElementNS(ns, 'rect');
    for (const [key, value] of Object.entries({x, y, width, height, class: cssClass})) {
      shape.setAttribute(key, value);
    }
    layer.append(shape);
  }
  if (!result) return;
  const outerWidth = result.empty ? lot.width : Math.max(lot.width, lot.left + plan.width);
  const outerDepth = result.empty ? lot.depth : Math.max(lot.depth, lot.front + plan.depth);
  const scale = Math.min(380 / outerWidth, 210 / outerDepth);
  const x = (440 - outerWidth * scale) / 2;
  const bottom = 230;
  rectangle(x, bottom - lot.depth * scale, lot.width * scale, lot.depth * scale, 'lot-line');
  if (result.empty) return;
  const left = x + lot.left * scale;
  const front = bottom - lot.front * scale;
  rectangle(left, front - result.depth * scale, result.width * scale, result.depth * scale, 'setback-line');
  rectangle(left, front - plan.depth * scale, plan.width * scale, plan.depth * scale,
    result.across < 0 || result.behind < 0 ? 'house-line over' : 'house-line');
}

function bindFitChecker(form) {
  const resultText = document.querySelector('#fit-status');
  const details = document.querySelector('#fit-detail');
  const drawing = document.querySelector('#lot-diagram');
  const fmt = new Intl.NumberFormat('en-US', { maximumFractionDigits: 2 });
  const ft = value => fmt.format(Math.abs(value)) + ' ft';
  const search = new URLSearchParams(location.search);
  const customLinks = document.querySelectorAll('[data-estimate-link]');
  const supplied = new Set();
  if (search.has('width') || search.has('depth')) {
    const applied = [];
    for (const [axis, setbacks] of [['width',['left','right']],['depth',['front','rear']]]) {
      const value = Number(search.get(axis));
      if (Number.isFinite(value) && value >= 0.01 && value <= 100000) {
        form.elements[axis].value = value;
        setbacks.forEach(side => { form.elements[side].value = 0; });
        applied.push(axis);
        supplied.add(axis);
      }
    }
    if (applied.length) {
      document.querySelector('.check .section-head p').textContent =
        'I’ve carried over the buildable ' + applied.join(' and ') + ' you entered. Those measurements already account for setbacks, so I’ve left the matching setbacks at zero. Fill in the remaining measurements from your property map.';
    }
  }
  function update(event) {
    const field = event?.target.name;
    if (['width','left','right'].includes(field)) supplied.add('width');
    if (['depth','front','rear'].includes(field)) supplied.add('depth');
    const lot = Object.fromEntries(['width', 'depth', 'front', 'rear', 'left', 'right']
      .map(key => [key, form.elements[key].valueAsNumber]));
    const option = form.elements.footprint.selectedOptions[0];
    const plan = { width: Number(option.dataset.width), depth: Number(option.dataset.depth) };
    const result = form.checkValidity() ? calculateEnvelope(lot, plan) : null;
    drawing.toggleAttribute('hidden', !result);
    document.querySelector('.fit-output .legend').hidden = !result;
    drawEnvelope(drawing, lot, plan, result);
    const inquiry = new URL('/house-plans/request-estimate.html', location.origin);
    const key = option.dataset.inquiry;
    const fitLink = document.querySelector('#inquiry');
    const selectedFront = document.querySelector('[data-option][aria-pressed="true"]');
    if (selectedFront) {
      inquiry.searchParams.set('plan', key);
      inquiry.searchParams.set('exterior', selectedFront.dataset.option);
      inquiry.searchParams.set('intent', 'lot-fit');
    } else {
      inquiry.searchParams.set('plan', key === 'fentress' ? 'custom-house-plan' : key);
      if (key === 'fentress') inquiry.searchParams.set('concept', key);
    }
    if (result && !result.empty) {
      for (const axis of ['width','depth']) {
        if (!selectedFront || supplied.has(axis)) inquiry.searchParams.set(axis, Number(result[axis].toFixed(2)));
      }
    }
    fitLink.href = inquiry.href;
    // Do not send incomplete measurements as a calculated fit.
    for (const link of customLinks) {
      if (link === fitLink) continue;
      const request = new URL(link.href);
      for (const axis of ['width','depth']) {
        const value = Number(inquiry.searchParams.get(axis));
        if (supplied.has(axis) && value >= 0.01 && value <= 100000) request.searchParams.set(axis, String(value));
        else request.searchParams.delete(axis);
      }
      link.href = request.href;
    }
    if (!result || result.empty) {
      resultText.textContent = result ? 'There’s no room left after those setbacks.' : 'Enter your lot dimensions and setbacks.';
      details.textContent = result ? 'Check the measurements on your property map.' : 'Use feet for all six measurements. If a setback doesn’t apply, enter 0.';
      return;
    }
    resultText.textContent = 'Space after setbacks: ' + ft(result.width) + ' wide × ' + ft(result.depth) + ' deep.';
    const gaps = [];
    if (result.across < 0) gaps.push(ft(result.across) + ' more width');
    if (result.behind < 0) gaps.push(ft(result.behind) + ' more depth');
    details.textContent = gaps.length ? option.value + ' needs ' + gaps.join(' and ') + '.' :
      option.value + ' fits the rectangle with ' + ft(result.across) + ' of width and ' + ft(result.behind) + ' of depth to spare.';
  }
  form.addEventListener('input', update);
  form.addEventListener('change', update);
  form.addEventListener('submit', event => event.preventDefault());
  update();
}

if (typeof document !== 'undefined') {
  const form = document.querySelector('#fit-form');
  if (form) bindFitChecker(form);
}
if (typeof module !== 'undefined') module.exports = { calculateEnvelope };
