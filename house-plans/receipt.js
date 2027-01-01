const query = new URLSearchParams(location.search);
const ref = query.get("ref");
if (/^VD-[0-9A-F]{16}$/.test(ref || "")) {
  const files = document.getElementById("send-files");
  if (files) files.href = "mailto:virginiadrafting@gmail.com?subject=" + encodeURIComponent("Project files for " + ref);
  document.getElementById("reference").textContent = "Your request number is " + ref + ".";
  if (query.get("sketch") === "yes") document.getElementById("sketch-confirmation").hidden = false;
  if (query.get("walkthrough") === "yes") document.getElementById("walkthrough-confirmation").hidden = false;
  const house = typeof estimatePlans !== "undefined" && estimatePlans.find(p => p.key === query.get("plan"));
  const front = house && house.fronts.find(e => e.key === query.get("exterior"));
  if (front) {
    const summary = document.getElementById("house-confirmation");
    const area = document.createElement("span");
    area.style.whiteSpace = "nowrap";
    area.textContent = front.area + " sq ft (est.)";
    summary.replaceChildren(house.name + " · " + front.name + " · ", area);
    summary.hidden = false;
  }
}
