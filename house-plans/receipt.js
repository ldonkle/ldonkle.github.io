const ref = new URLSearchParams(location.search).get("ref");
if (/^VD-[0-9A-F]{16}$/.test(ref || "")) document.getElementById("reference").textContent = "Your reference is " + ref + ".";
