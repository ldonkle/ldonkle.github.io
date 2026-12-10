const form = document.querySelector(".footprint-form");
const output = form.querySelector("output");
const estimateLinks = document.querySelectorAll("[data-estimate-link]");
function carryDimensions() {
  for (const link of estimateLinks) {
    const url = new URL(link.href);
    for (const axis of ["width", "depth"]) {
      const value = form.elements[axis].valueAsNumber;
      if (value >= 0.01 && value <= 100000) url.searchParams.set(axis, String(value));
      else url.searchParams.delete(axis);
    }
    link.href = url.href;
  }
}
function describeAxis(available, required, axis) {
  const difference = available - required;
  if (Math.abs(difference) < 0.000001) return "Exact match in " + axis;
  const amount = Number(Math.abs(difference).toFixed(3));
  return amount + " ft " + (difference < 0 ? "short" : "to spare") + " in " + axis;
}
form.addEventListener("input", () => {
  output.textContent = "";
  carryDimensions();
});
form.addEventListener("submit", event => {
  event.preventDefault();
  if (!form.reportValidity()) return;
  const width = form.elements.width.valueAsNumber;
  const depth = form.elements.depth.valueAsNumber;
  const widthResult = describeAxis(width, Number(form.dataset.width), "width");
  const depthResult = describeAxis(depth, Number(form.dataset.depth), "depth");
  output.textContent = widthResult + ". " + depthResult + ".";
  carryDimensions();
});
