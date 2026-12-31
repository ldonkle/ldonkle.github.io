(() => {
  const query = new URLSearchParams(window.location.search);
  const plan = document.getElementById("plan");
  const source = document.getElementById("preview-drawing");
  const caption = document.getElementById("preview-caption");
  const defaultImage = source.getAttribute("src");
  const defaultCaption = caption.textContent;
  const normalize = value => value.trim().toLowerCase().replace(/[\s_-]+/g, "-");
  const requested = normalize(query.get("plan") || "");
  const selected = Array.from(plan.options).find(option =>
    requested === option.dataset.key || requested === option.dataset.legacy || requested === normalize(option.value)
  );
  if (selected) plan.value = selected.value;
  if (query.get("walkthrough") === "yes") document.getElementById("walkthrough").checked = true;

  for (const name of ["width", "depth"]) {
    const field = document.getElementById(name);
    const value = (query.get(name) || "").trim();
    if (/^(?:\d+(?:\.\d+)?|\.\d+)$/.test(value) && Number.isFinite(Number(value)) && Number(value) >= Number(field.min) && Number(value) <= Number(field.max)) {
      field.value = value;
    }
  }

  const messageHint = document.getElementById("message-hint");
  const defaultHint = messageHint.textContent;
  const copy = Array.from(document.querySelectorAll("[data-townhome-copy]"), element => ({
    element, defaultText: element.textContent
  }));
  const targetField = document.getElementById("townhome-target");
  const units = document.getElementById("target-units");

  function updatePreview() {
    const choice = plan.selectedOptions[0];
    const townhome = choice.dataset.key === "townhome-plans-for-builders";
    targetField.hidden = !townhome;
    units.disabled = !townhome;
    for (const {element, defaultText} of copy) {
      element.textContent = townhome ? element.dataset.townhomeCopy : defaultText;
    }
    messageHint.textContent = choice.dataset.messageHint || defaultHint;
    source.src = choice.dataset.image || defaultImage;
    caption.textContent = choice.dataset.caption || defaultCaption;
  }

  const form = document.querySelector(".estimate-form");
  const status = document.getElementById("submit-status");
  const button = form.querySelector("button[type=submit]");
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (button.disabled) return;
    button.disabled = true;
    status.textContent = "Sending your request…";
    try {
      const reply = await fetch(form.action, {
        method: "POST",
        headers: {Accept: "application/json"},
        body: new URLSearchParams(new FormData(form))
      });
      if (reply.ok) {
        const {reference, walkthrough} = await reply.json();
        if (!/^VD-[0-9A-F]{16}$/.test(reference)) throw new Error("Missing confirmation");
        const receipt = new URL(form.dataset.receipt, location.origin);
        receipt.searchParams.set("ref", reference);
        if (walkthrough) receipt.searchParams.set("walkthrough", "yes");
        location.assign(receipt.href);
        return;
      }
      status.textContent = reply.headers.get("content-type")?.startsWith("text/plain") ? await reply.text() : "Your request could not be confirmed. Try again or email Luke below.";
    } catch {
      status.textContent = "Your request could not be confirmed. Try again or email Luke below.";
    }
    button.disabled = false;
  });

  updatePreview();
  plan.addEventListener("change", updatePreview);
})();
