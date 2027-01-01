(() => {
  const desktop = document.querySelector('header nav[aria-label="Main navigation"]');
  if (!desktop) return;
  const menu = document.createElement("details");
  menu.className = "small-menu";
  const toggle = document.createElement("summary");
  const icon = document.createElement("i");
  icon.setAttribute("aria-hidden", "true");
  toggle.append(icon, "Menu");
  const panel = document.createElement("div");
  panel.className = "small-menu-links";
  panel.setAttribute("role", "navigation");
  panel.setAttribute("aria-label", "Main navigation");
  menu.append(toggle, panel);
  function entry(name, href) {
    const link = document.createElement("a");
    link.href = href;
    link.textContent = name;
    if (link.pathname === location.pathname && !link.hash) link.setAttribute("aria-current", "page");
    panel.append(link);
  }
  function populate() {
    panel.replaceChildren();
    entry("Services", "/house-plans/residential-drafting.html");
    const samples = desktop.querySelector('a[href^="/house-plans/work-samples.html"]');
    entry("Work samples", samples?.href || "/house-plans/work-samples.html");
    entry("House plans", "/house-plans/#house-plans");
    entry("For builders", "/house-plans/builder-drafting-services.html");
    for (const local of desktop.querySelectorAll('a[href="#lot-fit"], a[href="#elevations"]')) {
      entry(local.textContent.trim(), local.href);
    }
    const custom = desktop.querySelector('a[href*="request-estimate"]');
    if (custom) entry(custom.textContent.trim(), custom.href);
    else if (!location.pathname.includes("request-estimate") && !location.pathname.includes("estimate-received")) {
      entry("Request an estimate", "/house-plans/request-estimate.html");
    }
  }
  // Refresh the plan/front and lot link each time the menu opens.
  populate();
  menu.addEventListener("toggle", () => { if (menu.open) populate(); });
  menu.addEventListener("keydown", event => {
    if (event.key === "Escape" && menu.open) {
      event.preventDefault();
      menu.open = false;
      toggle.focus();
    }
  });
  document.addEventListener("click", event => {
    if (menu.open && (!menu.contains(event.target) || panel.contains(event.target))) menu.open = false;
  });
  document.addEventListener("focusin", event => {
    if (menu.open && !menu.contains(event.target)) menu.open = false;
  });
  desktop.classList.add("wide-navigation");
  desktop.after(menu);
})();
