const filterForm = document.getElementById('plan-filters');
const widthInput = document.getElementById('max-width');
const depthInput = document.getElementById('max-depth');
const primaryInput = document.getElementById('primary-level');
const resultNote = document.getElementById('compare-status');
const rows = Array.from(document.querySelectorAll('.compare-table tbody tr'));

function dimensionValue(input) {
  if (input.validity.badInput) return NaN;
  return input.value === '' ? null : input.valueAsNumber;
}

function refreshComparison() {
  const width = dimensionValue(widthInput);
  const depth = dimensionValue(depthInput);
  const primary = primaryInput.value;
  const invalid = [width, depth].some(value => value !== null && (!Number.isFinite(value) || value <= 0));
  const params = new URLSearchParams();
  if (width > 0) params.set('width', width);
  if (depth > 0) params.set('depth', depth);
  let count = 0;
  for (const row of rows) {
    const matches = !invalid && (width === null || Number(row.dataset.width) <= width)
      && (depth === null || Number(row.dataset.depth) <= depth) && (!primary || row.dataset.primary === primary);
    row.hidden = !matches;
    if (matches) count++;
    const fitLink = row.querySelector('[data-fit-link]');
    fitLink.href = fitLink.dataset.fitLink + (params.size ? '?' + params : '') + '#lot-fit';
  }
  const filtersSet = width !== null || depth !== null || primary !== '';
  resultNote.textContent = invalid ? 'Enter a positive width or depth in feet.'
    : filtersSet ? 'Showing ' + count + ' of ' + rows.length + ' plans.' : 'Showing all ' + rows.length + ' plans.';
  document.getElementById('no-plans').hidden = count > 0 || invalid;
}
filterForm.hidden = false;
filterForm.addEventListener('input', refreshComparison);
filterForm.addEventListener('change', refreshComparison);
filterForm.addEventListener('submit', event => { event.preventDefault(); refreshComparison(); });
filterForm.addEventListener('reset', () => setTimeout(refreshComparison, 0));
refreshComparison();
