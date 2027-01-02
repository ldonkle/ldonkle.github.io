// Public marketing pages only. The receipt page has a private reference number.
(() => {
  const pixel = '1670352848106639';
  const preference = 'vdd.ad-choice.v1';
  const host = 'virginiadrafting.com';
  const locked = () => navigator.globalPrivacyControl === true || navigator.doNotTrack === '1';
  if (location.hostname !== host || location.protocol !== 'https:' ||
      !/^\d{10,20}$/.test(pixel) || window.fbq || document.getElementById('vdd-ads')) return;

  // Meta receives the browser URL and referrer. Don't load on unexpected queries,
  // receipt referrals, shared links, or pages carrying free text.
  function publicURL(url) {
    if (url.hostname !== host || /estimate-received|VD-[0-9a-f]{16}/i.test(url.href)) return false;
    if (!/^\/(?:index\.html|house-plans\/(?:[a-z0-9-]+\.html)?)?$/.test(url.pathname)) return false;
    if (url.hash && !/^#[a-z][a-z0-9_-]{0,48}$/i.test(url.hash)) return false;
    for (const [key, value] of url.searchParams) {
      if (!/^(?:plan|exterior|intent|concept|walkthrough|utm_(?:source|medium|campaign|content|term|id)|fbclid|gclid|width|depth)$/.test(key) ||
          !/^[a-z0-9_.~-]{1,512}$/i.test(value)) return false;
    }
    return true;
  }
  function safePage() {
    if (!publicURL(new URL(location.href))) return false;
    if (!document.referrer) return true;
    const ref = new URL(document.referrer);
    return ref.hostname === host ? publicURL(ref) : !ref.search && !ref.hash && ref.pathname === '/';
  }
  function choice() {
    if (locked()) return 'off';
    try { return localStorage.getItem(preference); } catch { return 'off'; }
  }
  let tracker;
  function start() {
    if (tracker || choice() !== 'on' || !safePage() || window.fbq) return;
    const queue = function () {
      if (queue.callMethod) queue.callMethod.apply(queue, arguments);
      else queue.queue.push(arguments);
    };
    Object.assign(queue, {push: queue, loaded: true, version: '2.0', queue: []});
    tracker = window.fbq = window._fbq = queue;
    tracker('consent', 'grant');
    tracker('set', 'autoConfig', false, pixel);
    tracker('init', pixel);
    tracker('track', 'PageView');
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://connect.facebook.net/en_US/fbevents.js';
    script.referrerPolicy = 'no-referrer';
    document.head.append(script);
  }
  function stop() {
    if (!tracker) return;
    tracker('consent', 'revoke');
    for (const name of ['_fbp','_fbc']) {
      for (const scope of ['', '; Domain=' + host]) {
        document.cookie = name + '=; Max-Age=0; Path=/; Secure; SameSite=Lax' + scope;
      }
    }
  }
  // Emitted only after the server confirms a request, including any uploaded photo.
  window.addEventListener('vdd:estimate-accepted', () => {
    try {
      if (location.pathname === '/house-plans/request-estimate.html' &&
          tracker && choice() === 'on' && safePage()) tracker('track', 'Lead');
    } catch { /* Measurement must never interfere with the confirmation. */ }
  });

  const section = document.createElement('section');
  section.id = 'vdd-ads';
  section.setAttribute('aria-label', 'Advertising cookies');
  section.innerHTML = `
    <style>
      #vdd-ads{color:#193c32;background:white;text-align:center;font:1rem/1.45 system-ui,sans-serif}
      #vdd-ads button{font:inherit;color:inherit;cursor:pointer;min-height:44px;padding:.48rem .95rem;background:white;border:1px solid #52746b;border-radius:4px}
      #vdd-ads [hidden]{display:none}
      #vdd-ads button[data-edit]{font-size:.9rem;border:0;text-decoration:underline;text-underline-offset:3px}
      #vdd-ads aside{position:fixed;z-index:80;bottom:.65rem;right:.65rem;box-sizing:border-box;max-height:50dvh;overflow:auto;width:min(27rem,100% - 1.3rem);text-align:left;background:white;border:1px solid #c1d1c8;border-radius:7px;box-shadow:0 4px 24px #102d2424;padding:.75rem}
      #vdd-ads p{font:inherit;color:inherit;margin:0 0 .6rem}
      html:has(#vdd-choice:not([hidden])){scroll-padding-bottom:11rem}
      #vdd-ads:has(#vdd-choice:not([hidden])){padding-bottom:11rem}
      #vdd-ads a{color:inherit;text-decoration:underline}
      #vdd-ads div{display:flex;gap:.65rem;flex-wrap:wrap}
      #vdd-ads div button{flex:1 1 auto}
      #vdd-ads :focus-visible{outline:3px solid #976020;outline-offset:2px}
      @media print{#vdd-ads{display:none}}
    </style>
    <button type="button" data-edit aria-controls="vdd-choice">Ad cookie settings</button>
    <aside hidden id="vdd-choice" aria-label="Optional Meta Pixel">
      <p>Allow <a href="https://www.facebook.com/privacy/policy/" rel="noreferrer" target="_blank">Meta</a> cookies to measure ads? Meta gets browser data, page visits and whether you requested an estimate.</p>
      <div><button type="button" data-off>Decline</button><button type="button" data-on>Allow</button></div>
    </aside>`;
  const panel = section.querySelector('aside');
  const edit = section.querySelector('[data-edit]');
  function show(open) {
    panel.hidden = !open;
    edit.setAttribute('aria-expanded', String(open));
  }
  function refresh() {
    const current = choice();
    show(!current);
    edit.textContent = locked() ? 'Ad cookies off by browser preference' :
      (current ? 'Ad cookie settings · ' + (current === 'on' ? 'On' : 'Off') : 'Ad cookie settings');
    edit.disabled = locked();
    if (current === 'on') {
      if (tracker) tracker('consent', 'grant');
      else start();
    } else stop();
  }
  function save(value) {
    try { localStorage.setItem(preference, value); } catch { /* default off */ }
    refresh();
    show(false);
  }
  edit.addEventListener('click', () => {
    show(panel.hidden);
    if (!panel.hidden) section.querySelector('[data-off]').focus();
  });
  section.querySelector('[data-off]').addEventListener('click', () => save('off'));
  section.querySelector('[data-on]').addEventListener('click', () => save('on'));
  window.addEventListener('storage', e => { if (!e.key || e.key === preference) refresh(); });
  window.addEventListener('pageshow', e => { if (e.persisted) refresh(); });
  document.body.append(section);
  refresh();
})();
