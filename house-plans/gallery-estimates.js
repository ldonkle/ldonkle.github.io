// Keep the service key, never the form contents, when browsing drawing samples.
(() => {
  const services = new Set(document.currentScript.dataset.services.split(" "));
  const setService = (link, key) => {
    const url = new URL(link.href);
    if (services.has(key) && key !== "general") url.searchParams.set("plan", key);
    else url.searchParams.delete("plan");
    link.href = url.href;
  };

  const plan = document.querySelector("#estimate-request #plan");
  if (plan) {
    const refresh = () => {
      for (const link of document.querySelectorAll('a[href*="/house-plans/work-samples.html"]')) {
        setService(link, plan.selectedOptions[0]?.dataset.key);
      }
    };
    refresh();
    plan.addEventListener("change", refresh);
    window.addEventListener("pageshow", refresh);
    return;
  }

  const key = new URLSearchParams(location.search).get("plan");
  for (const link of document.querySelectorAll('a[href*="/house-plans/request-estimate.html"]')) {
    setService(link, key);
  }

  const labels = {
    "custom-house-plan": "Get a custom house plan estimate",
    "existing-plan-revision": "Get a plan revision estimate",
    "builder-drafting": "Get a builder drafting estimate",
    "alternate-front-elevations": "Get a front elevation estimate",
    "cad-to-revit": "Get a CAD to Revit estimate"
  };
  for (const words of document.querySelectorAll("#gallery .study .words")) {
    const link = document.createElement("a");
    link.className = "tour-ask";
    link.style.cssText = "display:flex;width:fit-content;min-height:44px;margin-top:6px;color:var(--green)";
    link.href = "/house-plans/request-estimate.html";
    link.textContent = services.has(key) && labels[key] || "Request a free estimate";
    setService(link, key);
    words.append(link);
  }
})();
