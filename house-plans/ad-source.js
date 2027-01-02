// A tagged visit is one signal, separate from the visitor's own referral answer.
// Carry only the two approved values along these links, with no persistent state.
(() => {
  const tags = new URLSearchParams(location.search).getAll("vd_ad");
  const tag = tags[0];
  if (tags.length !== 1 || (tag !== "lot" && tag !== "base")) return;

  const label = tag === "lot" ? "Builder overflow" : "Revit base plans";
  const form = document.getElementById("estimate-request");
  if (form) form.dataset.adSource = label;

  // Resolve from this script, including when the preview is opened from disk.
  // The hosted site serves /assets/ and folder routes. The public export
  // and offline copy serve the script and HTML together in house-plans.
  const folder = new URL(".", document.currentScript.src);
  const root = new URL("..", folder);
  const hosted = folder.pathname.endsWith("assets/");
  const models = ["great-bridge", "bells-mill", "fentress", "mount-pleasant", "mill-creek-courtyard", "centerville"];
  const services = ["builder-drafting-services", "cad-to-revit-for-builders", "alternate-front-elevations",
    "residential-drafting", "work-samples", "request-estimate", "townhome-plans-for-builders", "narrow-lot-duplex-plans"];
  const paths = new Set([root.pathname, new URL("index.html", root).pathname]);
  if (hosted) {
    paths.add(new URL("request-estimate/received/", root).pathname);
    for (const name of models) paths.add(new URL("plans/" + name + "/", root).pathname);
    for (const name of services) paths.add(new URL(name + "/", root).pathname);
  } else {
    paths.add(folder.pathname);
    const publicPages = [
      "index", "estimate-received", "shallow-lot-house-plans", "narrow-lot-house-plans",
      "about", "alder-run-ranch", "chesapeake-building-guide", "custom-house-plans", "cypress-bend",
      "first-floor-primary", "heron-reach", "hickory-landing", "house-plan-modifications", "laurel-trace",
      "one-story-house-plans", "suffolk-building-guide", "two-story-house-plans",
      "virginia-beach-building-guide", "virginia-building-guides"
    ];
    for (const name of [...models, ...services, ...publicPages]) {
      paths.add(new URL(name + ".html", folder).pathname);
    }
  }

  const clickIds = new Set(["gclid", "gbraid", "wbraid", "dclid", "msclkid", "fbclid", "gad_source", "gad_campaignid"]);
  function stripClickIds(url) {
    for (const key of [...url.searchParams.keys()]) {
      if (clickIds.has(key.toLowerCase())) url.searchParams.delete(key);
    }
  }

  function carry(link) {
    const href = link.getAttribute("href");
    if (!href || href.startsWith("#") || typeof link.href !== "string") return;
    let url;
    try { url = new URL(href, location.href); } catch { return; }
    if (url.protocol === "mailto:" && url.pathname.toLowerCase() === "virginiadrafting@gmail.com") {
      stripClickIds(url);
      // Mail clients interpret a literal plus differently from a percent-encoded space.
      const existing = (url.searchParams.get("subject") || "").replace(/^\[Google Ads link - (Builder overflow|Revit base plans)\]\s*/i, "");
      url.searchParams.set("subject", "[Google Ads link - " + label + "] " + (existing || "Website inquiry"));
      const tagged = url.href.replaceAll("+", "%20");
      if (link.href !== tagged) link.href = tagged;
      return;
    }
    if (url.origin !== location.origin || url.protocol !== location.protocol || url.host !== location.host ||
        url.username || url.password || !paths.has(url.pathname)) return;
    // Same-page model selectors can regenerate URLs from location.href.
    stripClickIds(url);
    url.searchParams.set("vd_ad", tag);
    if (link.href !== url.href) link.href = url.href;
  }

  function scan(node) {
    if (node.nodeType !== 1) return;
    if (node.matches("a[href]")) carry(node);
    for (const link of node.querySelectorAll("a[href]")) carry(link);
  }
  scan(document.documentElement);
  // Mobile menus and galleries add whole blocks or individual links after load.
  // Lot and model selectors also replace existing hrefs as options change.
  const changes = new MutationObserver(records => {
    for (const record of records) {
      if (record.type === "childList") {
        for (const node of record.addedNodes) scan(node);
      } else if (record.target.matches("a[href]")) {
        carry(record.target);
      }
    }
  });
  changes.observe(document.documentElement, {childList: true, subtree: true, attributes: true, attributeFilter: ["href"]});
})();
