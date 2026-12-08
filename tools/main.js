(function () {
  var cfg = window.JANUSH || {};
  var b = document.querySelector('.burger'), n = document.getElementById('nav');
  function closeNav() { n.classList.remove('open'); b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-label', 'Open menu'); document.body.style.overflow = ''; }
  if (b && n) {
    b.addEventListener('click', function () {
      var o = n.classList.toggle('open');
      b.setAttribute('aria-expanded', o); b.setAttribute('aria-label', o ? 'Close menu' : 'Open menu');
      document.body.style.overflow = o ? 'hidden' : '';
    });
    n.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', closeNav); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeNav(); });
  }
  var t = document.getElementById('top');
  addEventListener('scroll', function () { t && t.classList.toggle('scrolled', scrollY > 8); }, { passive: true });

  // Remember where the visitor came from (first landing in this visit).
  var src = {};
  try {
    var q = new URLSearchParams(location.search), keys = ['utm_source', 'utm_medium', 'utm_campaign', 'gclid'];
    var saved = JSON.parse(sessionStorage.getItem('jn_src') || 'null');
    if (!saved) {
      saved = { ref: document.referrer ? new URL(document.referrer).hostname : '' };
      keys.forEach(function (k) { if (q.get(k)) saved[k] = q.get(k); });
      sessionStorage.setItem('jn_src', JSON.stringify(saved));
    }
    src = saved;
  } catch (e) {}

  var f = document.getElementById('enq');
  if (!f) return;
  var m = document.getElementById('msg'), btn = f.querySelector('button[type=submit]');
  function show(kind, text) { m.className = 'msg ' + kind; m.textContent = text; }
  function clear() { m.className = 'msg'; m.textContent = ''; }
  var steps = f.querySelectorAll('.step'), bars = f.querySelectorAll('.stepbar span'), cur = 1;
  f.classList.add('stepped');
  function go(n) {
    cur = n;
    steps.forEach(function (s) { s.hidden = Number(s.dataset.step) !== n; });
    bars.forEach(function (b, i) { b.classList.toggle('on', i < n); });
    var first = f.querySelector('.step[data-step="' + n + '"] input, .step[data-step="' + n + '"] select');
    if (first) first.focus({ preventScroll: true });
  }
  function step1ok() {
    if (!f.name.value.trim()) { show('err', 'Enter your name.'); f.name.focus(); return false; }
    if (f.phone.value.replace(/\D/g, '').length < 10) { show('err', 'Enter a 10-digit phone number.'); f.phone.focus(); return false; }
    clear(); return true;
  }
  go(1);
  f.querySelector('.next').addEventListener('click', function () { if (step1ok()) go(2); });
  f.querySelector('.back').addEventListener('click', function () { clear(); go(1); });
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    if (cur === 1) { if (step1ok()) go(2); return; }
    if (!step1ok()) { go(1); step1ok(); return; }
    var d = {}; new FormData(f).forEach(function (v, k) { d[k] = String(v).trim(); });
    var detail = [src.utm_source, src.utm_medium, src.utm_campaign].filter(Boolean).join(' / ');
    var payload = {
      customer_name: d.name,
      phone: d.phone,
      email: d.email || null,
      service_type: 'Interiors: ' + d.service,
      property_type: d.property || null,
      site_address: d.location || null,
      requirements: d.message || '',
      source: src.utm_source ? 'Janush Interiors Website (' + src.utm_source + ')' : 'Janush Interiors Website',
      campaign: src.utm_campaign || '',
      source_detail: detail || (src.ref ? 'Referrer: ' + src.ref : 'Direct'),
      landing_page: location.pathname,
      website: d.website || ''
    };
    if (!cfg.live) { show('ok', 'Preview: the form is not sent from the preview. On the live site this goes straight to the Janush CRM.'); return; }
    btn.disabled = true; btn.textContent = 'Sending…';
    fetch(cfg.url + '/rest/v1/rpc/submit_public_incoming_lead', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', apikey: cfg.key },
      body: JSON.stringify({ payload: payload })
    }).then(function (r) {
      if (r.ok) { f.reset(); go(1); show('ok', 'Request sent. We will call you within one working day.'); return; }
      return r.json().then(function (j) {
        var msg = (j && j.message) || '';
        show('err', /^(Please|Too many|We are receiving)/.test(msg) ? msg : 'Request not sent. Call or WhatsApp us on ' + cfg.phone + '.');
      });
    }).catch(function () {
      show('err', 'Request not sent. Check your connection, or call or WhatsApp us on ' + cfg.phone + '.');
    }).finally(function () { btn.disabled = false; btn.textContent = 'Request a quote'; });
  });
})();
