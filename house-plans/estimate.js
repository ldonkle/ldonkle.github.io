(() => {
  const query = new URLSearchParams(window.location.search);
  const plan = document.getElementById("plan");
  const builderServices = document.getElementById("builder-services");
  builderServices.hidden = builderServices.disabled = false;
  const source = document.getElementById("preview-drawing");
  const caption = document.getElementById("preview-caption");
  const defaultImage = source.getAttribute("src");
  const defaultImageAlt = source.alt;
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
  const form = document.getElementById("estimate-request");
  const message = form.elements.message;
  const limit = document.getElementById("message-limit");
  const callback = document.getElementById("callback");
  const phone = document.getElementById("callback-phone");
  const bestTime = document.getElementById("callback-time");
  const discovery = document.getElementById("discovery");
  const aiSearch = document.getElementById("ai-search");
  const sendHelp = document.getElementById("send-help");
  const emailHelp = sendHelp.textContent;
  document.getElementById("callback-choice").hidden = false;
  document.getElementById("discovery-fields").hidden = false;
  if (query.get("callback") === "1") callback.checked = true;
  const extra = document.getElementById("lot-details");
  const intro = document.querySelector(".estimate-lede");
  const messageLabel = document.querySelector('label[for="message"] b');
  const serviceIntro = document.querySelector(".estimate-intro .kicker");
  const defaultService = serviceIntro.textContent;
  const linkHint = document.getElementById("link-hint");
  const defaultLinkHint = Array.from(linkHint.childNodes);
  const moreFields = document.getElementById("more-fields");
  const additional = document.getElementById("additional-fields");
  const walkthrough = document.getElementById("walkthrough");
  const builderRequests = new Map([
    ["one-builder-plan", {
      heading: "Get a quote for one lot",
      intro: "I’ll reply within 1–2 business days. The quote is free. Paid drafting starts only after you approve the scope, fee and first review date. One lot is enough.",
      question: "What changes on this lot?",
      example: "For example, reverse the garage and add the covered porch. First review needed next Friday.",
      link: "Plan or redline link"
    }],
    ["production-plan", {
      heading: "Get a base plan quote",
      intro: "Start with one model. I’ll reply within 1–2 business days. Your free quote will spell out the sheets, revisions, file formats, reuse terms and review date.",
      question: "What belongs in the master plan?",
      example: "For example, one two-story plan, three fronts and a screened porch option. We need the editable Revit model.",
      link: "Layout or option list link"
    }],
    ["builder-overflow", {
      heading: "Check multiple start dates",
      intro: "I’ll reply within 1–2 business days to discuss which lots I can cover. We’ll agree on a fee and review date for each lot before work starts.",
      question: "Which lots are coming up first?",
      example: "For example, two starts on the same plan. The garage reversal is due first, then the porch option.",
      link: "Schedule or redline link"
    }]
  ]);
  function showAdditionalFields(show) {
    moreFields.setAttribute("aria-expanded", String(show));
    additional.hidden = !show;
  }
  moreFields.addEventListener("click", () => showAdditionalFields(additional.hidden));
  additional.addEventListener("invalid", () => showAdditionalFields(true), true);
  const chosen = document.getElementById("selected-house");
  const options = document.getElementById("front-options");
  const change = document.getElementById("change-front");
  const street = document.getElementById("chosen-street");
  const picks = document.getElementById("front-picks");
  const houses = typeof estimatePlans === "undefined" ? [] : estimatePlans;
  const preferences = new Map();
  if (selected) preferences.set(selected.dataset.key, query.get("exterior"));
  const fitPrompt = "I’d like to check how Fentress fits my lot. ";
  let preset = query.get("intent") === "lot-fit" && selected?.dataset.key === "fentress" && !form.elements.message.value;
  if (preset) form.elements.message.value = fitPrompt;
  form.elements.message.addEventListener("input", () => { preset = false; });
  if (form.elements.width.value || form.elements.depth.value) extra.open = true;
  extra.addEventListener("invalid", () => { extra.open = true; }, true);

  function updateContactFields() {
    document.getElementById("callback-fields").hidden = !callback.checked;
    phone.disabled = bestTime.disabled = !callback.checked;
    phone.required = callback.checked;
    sendHelp.textContent = callback.checked ? "I’ll use your email to arrange a time to talk." : emailHelp;
    const showDetail = discovery.selectedOptions[0].hasAttribute("data-ai");
    document.getElementById("discovery-detail").hidden = !showDetail;
    aiSearch.disabled = !showDetail;
    checkMessage();
  }

  function contactNotes() {
    return [
      ["Call requested", callback.checked && phone.value.trim()],
      ["Best time", callback.checked && bestTime.value.trim()],
      ["First found through", discovery.value],
      ["Google Ads link", form.dataset.adSource],
      ["Looking for", !aiSearch.disabled && aiSearch.value.trim()]
    ].filter(([, value]) => value);
  }

  // The receiver accepts a fixed list of plan names. Keep the specific service
  // and contact details in its message field without changing the textarea.
  function fullMessage() {
    const choice = plan.selectedOptions[0];
    const notes = contactNotes().map(([label, value]) => label + ": " + value);
    if (choice.dataset.category) notes.unshift("Builder service: " + choice.value);
    return notes.length ? message.value + "\n\n" + notes.join("\n") : message.value;
  }

  function checkMessage() {
    const count = fullMessage().length - message.maxLength;
    let error = "";
    if (message.value && !message.value.trim()) error = "Please describe your project.";
    if (count > 0) error = "Please shorten your project details by " + count +
      (count === 1 ? " character." : " characters.");
    message.setCustomValidity(error);
    limit.hidden = !error;
    limit.textContent = error;
    return !error;
  }

  callback.addEventListener("change", updateContactFields);
  discovery.addEventListener("change", updateContactFields);
  form.addEventListener("input", checkMessage);

  function showOptions(open) {
    options.hidden = !open;
    change.setAttribute("aria-expanded", String(open));
    change.textContent = open ? "Done" : form.elements.exterior?.value ? "Change exterior" : "Choose exterior";
  }
  change.addEventListener("click", () => showOptions(options.hidden));

  function rememberSelection() {
    const url = new URL(location.href);
    const key = plan.selectedOptions[0].dataset.key;
    url.searchParams.set("plan", key);
    const front = form.elements.exterior?.value;
    if (front) url.searchParams.set("exterior", front);
    else url.searchParams.delete("exterior");
    if (key !== selected?.dataset.key) {
      url.searchParams.delete("intent");
      url.searchParams.delete("concept");
    }
    history.replaceState(history.state, "", url);
  }

  function showHouse(house) {
    const front = house.fronts.find(item => item.key === preferences.get(house.key));
    const example = front || house.fronts[0];
    const areas = [...new Set(house.fronts.map(item => item.area))];
    const area = front ? front.area : areas.join(" or ");
    document.getElementById("chosen-name").textContent = house.name + (front ? " · " + front.name : "");
    const facts = document.getElementById("chosen-facts");
    const rooms = document.createElement("span");
    rooms.textContent = house.beds + " beds · " + house.baths + " baths";
    facts.replaceChildren(area + " sq ft (est.) ", rooms);
    if (options.hidden) change.textContent = front ? "Change exterior" : "Choose exterior";
    street.src = example.src;
    street.alt = example.alt;
    document.getElementById("front-note").textContent = front ? "Illustrated street view" :
      example.name + " shown as an example. You can decide on an exterior later.";
  }

  function populateOptions(house) {
    for (const item of [...house.fronts, {key:"", name:"No preference"}]) {
      const label = document.createElement("label");
      const radio = document.createElement("input");
      radio.type = "radio";
      radio.name = "exterior";
      radio.value = item.key;
      radio.setAttribute("form", form.id);
      radio.checked = item.key === (preferences.get(house.key) || "");
      label.append(radio, item.name);
      picks.append(label);
    }
    showHouse(house);
  }
  picks.addEventListener("change", event => {
    const house = houses.find(item => item.key === plan.selectedOptions[0].dataset.key);
    preferences.set(house.key, event.target.value);
    showHouse(house);
    rememberSelection();
  });

  function updatePreview() {
    const choice = plan.selectedOptions[0];
    const townhome = choice.dataset.key === "townhome-plans-for-builders";
    targetField.hidden = !townhome;
    units.disabled = !townhome;
    for (const {element, defaultText} of copy) {
      element.textContent = townhome ? element.dataset.townhomeCopy : defaultText;
    }
    messageHint.textContent = choice.dataset.messageHint || defaultHint;
    const service = builderRequests.get(choice.dataset.key);
    serviceIntro.textContent = service ? "Builder services · Luke Donkle" : defaultService;
    message.placeholder = service?.example || "";
    if (service) linkHint.textContent = "A description is enough for now. If you have permission to share a file, remove buyer details or send a redacted copy by email later.";
    else linkHint.replaceChildren(...defaultLinkHint);
    form.classList.toggle("builder-request", Boolean(service));
    moreFields.hidden = !service;
    showAdditionalFields(!service || extra.open || walkthrough.checked || Boolean(discovery.value));
    if (service) {
      document.querySelector("h1").textContent = service.heading;
      intro.textContent = service.intro;
      messageLabel.textContent = service.question;
      document.querySelector('label[for="link"] b').textContent = service.link;
      button.textContent = button.dataset.builderLabel;
    }
    const house = houses.find(item => item.key === choice.dataset.key);
    chosen.hidden = !house;
    document.getElementById("drawing-example").hidden = Boolean(house);
    picks.replaceChildren();
    showOptions(false);
    if (house) {
      if (!house.fronts.some(item => item.key === preferences.get(house.key))) preferences.delete(house.key);
      intro.textContent = "Tell me where you’re building and what you’d like to change. I’ll reply by email within 1–2 business days.";
      messageLabel.textContent = "What do you have in mind?";
      messageHint.textContent = "A rough idea is fine. Include your city and state if you know them.";
      populateOptions(house);
    } else {
      source.src = choice.dataset.image || defaultImage;
      source.alt = choice.dataset.imageAlt || defaultImageAlt;
      caption.textContent = choice.dataset.caption || defaultCaption;
    }
    updateContactFields();
  }

  // Optional review uses the same form controls as the real POST. Never put
  // the email, project message or sketch link into a URL or browser storage.
  const review = document.getElementById("request-review");
  const reviewButton = document.getElementById("review");
  const status = document.getElementById("submit-status");
  const button = form.querySelector("button[type=submit]");
  let sending = false;

  // The two pickers have no name. Never submit the original file, filename
  // or EXIF data. Only the re-encoded preview is attached to the request.
  const photoField = document.getElementById("sketch-field");
  const camera = document.getElementById("photo-camera");
  const library = document.getElementById("photo-library");
  const preview = document.getElementById("photo-preview");
  const thumb = document.getElementById("photo-image");
  const notice = document.getElementById("photo-status");
  const remove = document.getElementById("photo-remove");
  let photo = null, photoURL = "", generation = 0;
  let photoState = "empty";
  function clearPhoto() {
    generation++;
    photo = null;
    photoState = "empty";
    camera.value = library.value = "";
    if (photoURL) URL.revokeObjectURL(photoURL);
    photoURL = "";
    thumb.removeAttribute("src");
    thumb.hidden = preview.hidden = true;
    notice.textContent = "";
    notice.removeAttribute("data-error");
    fieldsForPhoto();
  }
  function fieldsForPhoto() {
    const building = photoState === "preparing";
    const blocked = building || photoState === "error";
    button.disabled = reviewButton.disabled = blocked;
    remove.textContent = building ? "Cancel" : blocked ? "Continue without photo" : "Remove photo";
  }
  async function preparePhoto(file) {
    const temp = URL.createObjectURL(file);
    const original = new Image();
    const canvas = document.createElement("canvas");
    try {
      await new Promise((resolve, reject) => {
        original.onload = resolve;
        original.onerror = reject;
        original.src = temp;
      });
      const w = original.naturalWidth, h = original.naturalHeight;
      if (!w || !h || w*h > 64000000) throw new Error("Unsupported photo dimensions");
      // Browsers apply the camera orientation before drawing to the canvas.
      // Keep fine pencil lines legible. Only scale down a second time for
      // unusually dense photos and never send an unprocessed fallback.
      for (const [edge, quality] of [[2880,.91],[2560,.84],[2160,.79],[1800,.73]]) {
        const scale = Math.min(1, edge / Math.max(w, h));
        canvas.width = Math.max(1, Math.round(w*scale));
        canvas.height = Math.max(1, Math.round(h*scale));
        const ctx = canvas.getContext("2d", {alpha:false});
        ctx.fillStyle = "#fff";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.imageSmoothingQuality = "high";
        ctx.drawImage(original, 0, 0, canvas.width, canvas.height);
        const blob = await new Promise(resolve => canvas.toBlob(resolve, "image/jpeg", quality));
        if (blob?.type === "image/jpeg" && blob.size && blob.size <= 2*1024*1024) return blob;
      }
      throw new Error("Could not fit photo");
    } finally {
      original.removeAttribute("src");
      canvas.width = canvas.height = 1;
      URL.revokeObjectURL(temp);
    }
  }
  async function pickPhoto(event) {
    const file = event.target.files?.[0];
    if (!file || photoField.disabled) return;
    clearPhoto();
    const turn = generation;
    const tooLarge = file.size > 25*1024*1024;
    photoState = "preparing";
    fieldsForPhoto();
    preview.hidden = false;
    notice.textContent = "Preparing your photo…";
    try {
      if (tooLarge || !file.size || (file.type && !/^image\/(jpeg|pjpeg|jpg|png|webp|heic|heif|avif|bmp)$/i.test(file.type))) throw new Error("Unsupported image");
      const result = await preparePhoto(file);
      if (turn !== generation) return;
      photoURL = URL.createObjectURL(result);
      photo = result;
      thumb.src = photoURL;
      thumb.hidden = false;
      photoState = "ready";
      notice.textContent = "This photo will go with your request. Choose another to replace it.";
    } catch {
      if (turn !== generation) return;
      photoState = "error";
      notice.dataset.error = "";
      notice.textContent = tooLarge
        ? "That photo is over 25 MB. Try a smaller photo or a screenshot."
        : "I couldn’t open that photo. Try a JPG, PNG or a screenshot. You can also email it to me later.";
    }
    fieldsForPhoto();
  }
  if (typeof HTMLCanvasElement.prototype.toBlob === "function" && typeof URL.createObjectURL === "function") {
    camera.addEventListener("change", pickPhoto);
    library.addEventListener("change", pickPhoto);
    remove.addEventListener("click", () => {
      clearPhoto();
      library.focus();
    });
    photoField.hidden = false;
  }

  reviewButton.hidden = typeof review.showModal !== "function";
  reviewButton.addEventListener("click", () => {
    checkMessage();
    if (sending || reviewButton.disabled || !form.reportValidity()) return;
    const data = new FormData(form);
    const fields = document.getElementById("review-fields");
    fields.replaceChildren();
    const line = (label, value) => {
      if (!value) return;
      const term = document.createElement("dt");
      const detail = document.createElement("dd");
      term.textContent = label;
      detail.textContent = value;
      fields.append(term, detail);
    };
    const house = houses.find(item => item.name === data.get("plan"));
    const front = house?.fronts.find(item => item.key === data.get("exterior"));
    line("House plan or service", data.get("plan"));
    if (house) line("Front elevation", front ? front.name + " · " + front.area + " sq ft (est.)" : "No preference");
    line("Project details", data.get("message"));
    line("Reply to", data.get("email"));
    for (const [label, value] of contactNotes()) line(label, value);
    for (const axis of ["width", "depth"]) {
      if (data.get(axis)) line("Buildable " + axis, data.get(axis) + " ft");
    }
    line("Target unit count", data.get("target_units"));
    line("Shared file or folder", data.get("link"));
    if (photo) {
      const label = document.createElement("dt");
      label.textContent = "Sketch photo";
      const image = document.createElement("img");
      image.className = "review-photo";
      image.alt = "Photo you’re sending with your request";
      image.src = photoURL;
      const value = document.createElement("dd");
      value.append(image);
      fields.append(label, value);
    }
    if (data.get("walkthrough") === "yes") line("Optional service", "3D video walkthrough");
    review.showModal();
  });
  document.getElementById("edit-request").addEventListener("click", () => review.close());
  document.getElementById("confirm-send").addEventListener("click", () => {
    review.close();
    form.requestSubmit();
  });
  function resetSending() {
    sending = false;
    photoField.disabled = false;
    form.removeAttribute("aria-busy");
    fieldsForPhoto();
  }
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (sending || button.disabled) return;
    if (!checkMessage()) {
      form.reportValidity();
      return;
    }
    sending = true;
    button.disabled = reviewButton.disabled = photoField.disabled = true;
    form.setAttribute("aria-busy", "true");
    status.textContent = photo ? "Sending your request and photo…" : "Sending your request…";
    try {
      const data = new FormData(form);
      const {category} = plan.selectedOptions[0].dataset;
      if (category) data.set("plan", plan.querySelector('[data-key="' + category + '"]').value);
      data.set("message", fullMessage());
      const route = form.dataset.adSource;
      if (route === "Builder overflow") data.set("vd_ad", "lot");
      if (route === "Revit base plans") data.set("vd_ad", "base");
      if (photo) data.append("sketch", photo, "sketch.jpg");
      const reply = await fetch(form.action, {
        method: "POST",
        headers: {Accept: "application/json"},
        body: photo ? data : new URLSearchParams(data)
      });
      if (reply.ok) {
        const {reference, walkthrough, sketch, plan:houseKey, exterior} = await reply.json();
        if (!/^VD-[0-9A-F]{16}$/.test(reference)) throw new Error("Missing confirmation");
        const receipt = new URL(form.dataset.receipt, location.origin);
        receipt.searchParams.set("ref", reference);
        if (data.has("vd_ad")) receipt.searchParams.set("vd_ad", data.get("vd_ad"));
        if (photo && sketch !== true) throw new Error("Missing photo confirmation");
        if (sketch) receipt.searchParams.set("sketch", "yes");
        if (walkthrough) receipt.searchParams.set("walkthrough", "yes");
        if (houseKey && exterior) {
          receipt.searchParams.set("plan", houseKey);
          receipt.searchParams.set("exterior", exterior);
        }
        try { window.dispatchEvent(new Event("vdd:estimate-accepted")); } catch {}
        location.assign(receipt.href);
        return;
      }
      status.textContent = reply.headers.get("content-type")?.startsWith("text/plain") ? await reply.text() : "I can’t confirm your request went through. Please try again or email me at the address below.";
    } catch {
      status.textContent = "I can’t confirm your request went through. Please try again or email me at the address below.";
    }
    resetSending();
    status.setAttribute("tabindex", "-1");
    status.focus();
  });

  updatePreview();
  plan.addEventListener("change", () => {
    if (preset && plan.selectedOptions[0].dataset.key !== "fentress") {
      if (form.elements.message.value === fitPrompt) form.elements.message.value = "";
      preset = false;
    }
    updatePreview();
    rememberSelection();
  });
  window.addEventListener("pageshow", event => {
    if (event.persisted) {
      resetSending();
      status.textContent = "";
      updatePreview();
    }
  });
})();
