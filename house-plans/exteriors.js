/* Uses the common drawing viewer and the per-page plan configuration from site.js. */
(() => {
  const options = plan.exteriors;
  const url = new URL(location.href);
  let active = options.find(o => o.key === url.searchParams.get('exterior')) || options[0];
  let angle = 'street';
  let level = 'main';

  function showDrawing(target, key) {
    updateDrawing(target + '-img', key);
    updateViewButtons([target + '-view'], key);
  }

  function display() {
    select('option', active.key);
    select('angle', angle);
    select('level', level);
    el('area').textContent = active.area;
    el('style-name').textContent = active.name;
    el('option-caption').textContent = active.note;
    showDrawing('exterior', active[angle]);
    showDrawing('plan', active[level]);
    // Keep existing buildable dimensions when changing the front or floor.
    for (const link of [...estimateLinks, ...document.querySelectorAll('[data-cost-tool]')]) {
      const request = new URL(link.href);
      request.searchParams.set('exterior', active.key);
      link.href = request.href;
    }
  }

  function choose(key, scroll) {
    active = options.find(o => o.key === key);
    if (scroll) angle = 'street';
    display();
    const next = new URL(location.href);
    next.searchParams.set('exterior', active.key);
    if (scroll) next.hash = 'comparison';
    history.replaceState(null, '', next);
    if (scroll) {
      el('comparison').scrollIntoView({block: 'start'});
      document.querySelector('[data-option][aria-pressed="true"]').focus({preventScroll: true});
    }
  }

  for (const btn of document.querySelectorAll('[data-option]')) {
    btn.addEventListener('click', () => choose(btn.dataset.option, false));
  }
  for (const btn of document.querySelectorAll('[data-angle]')) {
    btn.addEventListener('click', () => { angle = btn.dataset.angle; display(); });
  }
  for (const btn of document.querySelectorAll('[data-level]')) {
    btn.addEventListener('click', () => { level = btn.dataset.level; display(); });
  }
  for (const link of document.querySelectorAll('[data-choose]')) {
    const target = new URL(location.href);
    target.searchParams.set('exterior', link.dataset.choose);
    target.hash = 'comparison';
    link.href = target;
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      choose(link.dataset.choose, true);
    });
  }
  display();
})();
