const query = new URLSearchParams(location.search);
const ref = query.get("ref");
if (/^VD-[0-9A-F]{16}$/.test(ref || "")) {
  document.getElementById("reference").textContent = "Your reference is " + ref + ".";
  if (query.get("walkthrough") === "yes") document.getElementById("walkthrough-confirmation").hidden = false;
}
