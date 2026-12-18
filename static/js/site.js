(function () {
  var btn = document.getElementById('menu-btn'), menu = document.getElementById('menu');
  if (btn) btn.addEventListener('click', function () {
    var open = menu.classList.toggle('hidden') === false;
    btn.setAttribute('aria-expanded', open);
  });
  var q = document.getElementById('search');
  if (q) q.addEventListener('input', function () {
    var v = q.value.trim().toLowerCase(), shown = 0;
    document.querySelectorAll('.sofa-card').forEach(function (c) {
      var ok = c.dataset.name.indexOf(v) !== -1;
      c.classList.toggle('hidden', !ok); if (ok) shown++;
    });
    document.getElementById('none').classList.toggle('hidden', shown > 0);
  });
  document.querySelectorAll('.thumb').forEach(function (t) {
    t.addEventListener('click', function () {
      document.getElementById('main-img').src = t.dataset.src;
      document.querySelectorAll('.thumb').forEach(function (x) { x.classList.toggle('is-on', x === t); });
    });
  });
  var hid = document.getElementById('id_material');
  document.querySelectorAll('.mat').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('.mat').forEach(function (x) { x.classList.remove('bg-walnut', 'text-stone-50', 'border-walnut'); });
      b.classList.add('bg-walnut', 'text-stone-50', 'border-walnut'); if (hid) hid.value = b.dataset.id;
    });
  });

  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* hero carousel: auto-rotating, no controls */
  var hero = document.getElementById('hero');
  if (hero) {
    var slides = hero.querySelectorAll('.hero-slide'), cur = 0, prevT = null, timer = null;
    var show = function (n) {
      var old = cur; cur = (n + slides.length) % slides.length;
      if (old === cur) return;
      slides.forEach(function (s) { s.classList.remove('is-prev'); });
      slides[old].classList.remove('is-active'); slides[old].classList.add('is-prev');
      clearTimeout(prevT); prevT = setTimeout(function () { slides[old].classList.remove('is-prev'); }, 800);
      slides[cur].classList.add('is-active');
    };
    var play = function () { if (timer) clearInterval(timer); timer = null; if (!reduce && slides.length > 1) timer = setInterval(function () { show(cur + 1); }, 4500); };
    document.addEventListener('visibilitychange', function () { if (document.hidden) { clearInterval(timer); timer = null; } else play(); });
    play();
  }
  /* click ripple on buttons */
  if (!reduce) document.addEventListener('click', function (e) {
    var el = e.target.closest('button:not(.no-fx), a[class~="rounded-full"]');
    if (!el) return;
    if (getComputedStyle(el).position === 'static') el.style.position = 'relative';
    el.style.overflow = 'hidden';
    var r = el.getBoundingClientRect(), d = Math.max(r.width, r.height) * 2, sp = document.createElement('span');
    sp.className = 'ripple';
    sp.style.cssText = 'width:' + d + 'px;height:' + d + 'px;left:' + (e.clientX - r.left - d / 2) + 'px;top:' + (e.clientY - r.top - d / 2) + 'px';
    el.appendChild(sp); setTimeout(function () { sp.remove(); }, 650);
  });

  /* enquiry form validation */
  document.querySelectorAll('form.enq').forEach(function (f) {
    var biz = f.querySelector('#biz-wrap');
    function toggleBiz() {
      var c = f.querySelector('input[name=customer_type]:checked'), v = c ? c.value : 'retail';
      biz.classList.toggle('hidden', !(v === 'shop' || v === 'business'));
    }
    f.querySelectorAll('input[name=customer_type]').forEach(function (r) { r.addEventListener('change', toggleBiz); });
    f.addEventListener('change', function (e) { if (e.target.name === 'customer_type') toggleBiz(); });
    f.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('label')) setTimeout(toggleBiz, 0); });
    toggleBiz();
    function setErr(i, m) { var w = i.closest('.fld'); if (!w) return; w.classList.toggle('has-error', !!m); w.querySelector('.err').textContent = m || ''; }
    function check(i) {
      var v = i.value.trim(), n = i.name, m = '';
      if (n === 'name' && !v) m = 'Please enter your name.';
      else if (n === 'phone') {
        var d = v.replace(/\D/g, '');
        if (!v) m = 'Please enter a phone number we can call or WhatsApp.';
        else if (!/^[0-9+\-\s()]+$/.test(v) || d.length < 7 || d.length > 15) m = 'Please enter a valid phone number (7 to 15 digits).';
      }
      else if (n === 'business_name' && !biz.classList.contains('hidden') && !v) m = 'Please enter your shop or company name.';
      else if (n === 'email' && v && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)) m = 'Please enter a valid email address, or leave it empty.';
      else if (n === 'quantity' && v && !/^[1-9][0-9]*$/.test(v)) m = 'Please enter a whole number, or leave it empty.';
      setErr(i, m); return !m;
    }
    var inputs = f.querySelectorAll('input[name=name],input[name=phone],input[name=business_name],input[name=email],input[name=quantity]');
    inputs.forEach(function (i) {
      i.addEventListener('blur', function () { check(i); });
      i.addEventListener('input', function () { if (i.closest('.fld').classList.contains('has-error')) check(i); });
    });
    var btn = f.querySelector('[type=submit]'), label = btn ? btn.innerHTML : '', alertBox = f.querySelector('.enq-alert');
    function showAlert(m) { if (alertBox) { alertBox.textContent = m; alertBox.classList.toggle('hidden', !m); } }
    function busy(on) { if (!btn) return; btn.disabled = on; btn.innerHTML = on ? '<span class="spin"></span>Sending\u2026' : label; }
    function done(msg) {
      busy(false);
      var p = document.createElement('div');
      p.className = 'enq-ok py-8 text-center'; p.setAttribute('role', 'status');
      p.innerHTML = '<div class="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-olive text-2xl text-white">&#10003;</div><h3 class="font-display text-3xl font-semibold">Thank you!</h3><p class="mx-auto mt-2 max-w-sm text-sm"></p><button type="button" class="enq-again mt-6 rounded-full border border-stone-400 px-5 py-2 text-sm">Send another enquiry</button>';
      p.querySelector('p').textContent = msg;
      f.classList.add('hidden'); f.parentNode.insertBefore(p, f.nextSibling);
      p.scrollIntoView({ behavior: 'smooth', block: 'center' });
      p.querySelector('.enq-again').addEventListener('click', function () {
        p.remove(); f.reset(); toggleBiz();
        f.querySelectorAll('.fld').forEach(function (w) { w.classList.remove('has-error'); w.querySelector('.err').textContent = ''; });
        f.classList.remove('hidden');
      });
    }
    f.addEventListener('submit', function (e) {
      showAlert('');
      var bad = null;
      inputs.forEach(function (i) { if (!check(i) && !bad) bad = i; });
      if (bad) { e.preventDefault(); bad.focus(); return; }
      if (!window.fetch || !window.FormData) { busy(true); return; }
      e.preventDefault(); busy(true);
      fetch(f.action, { method: 'POST', body: new FormData(f), credentials: 'same-origin', headers: { 'X-Requested-With': 'XMLHttpRequest' } })
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
        .then(function (res) {
          if (res.ok && res.j.ok) return done(res.j.message);
          var errs = res.j.errors || {}, first = null;
          Object.keys(errs).forEach(function (k) {
            var inp = f.querySelector('[name="' + k + '"]');
            if (inp && inp.closest('.fld')) { setErr(inp, errs[k]); if (!first) first = inp; } else showAlert(errs[k]);
          });
          if (first) first.focus();
          busy(false);
        })
        .catch(function () { showAlert('Sorry, we could not send your enquiry. Please check your connection and try again.'); busy(false); });
    });
    window.addEventListener('pageshow', function () { busy(false); });
  });
})();

/* Fade sections in as they scroll into view */
(function () {
  var els = document.querySelectorAll('[data-reveal]');
  if (!els.length || !('IntersectionObserver' in window)) { els.forEach(function (e) { e.classList.add('is-in'); }); return; }
  var io = new IntersectionObserver(function (items) {
    items.forEach(function (i) { if (i.isIntersecting) { i.target.classList.add('is-in'); io.unobserve(i.target); } });
  }, { rootMargin: '0px 0px -8% 0px' });
  els.forEach(function (e) { io.observe(e); });
})();

/* 3D tilt: the whole photo (with its name) follows the pointer */
(function () {
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  if (!fine || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.querySelectorAll('[data-tilt]').forEach(function (zone) {
    var ph = zone.querySelector('.photo'), raf = 0;
    if (!ph) return;
    var set = function (v) { for (var k in v) ph.style.setProperty(k, v[k]); };
    zone.addEventListener('pointermove', function (e) {
      var r = zone.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      var m = r.width > 800 ? .55 : 1;
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(function () {
        ph.classList.add('is-tilting');
        set({ '--ry': (x * 14 * m) + 'deg', '--rx': (-y * 11 * m) + 'deg', '--s': r.width > 800 ? '1.015' : '1.035', '--tx': (x * -9) + 'px', '--ty': (y * -9) + 'px' });
      });
    });
    zone.addEventListener('pointerleave', function () {
      cancelAnimationFrame(raf); ph.classList.remove('is-tilting');
      set({ '--ry': '0deg', '--rx': '0deg', '--s': '1', '--tx': '0px', '--ty': '0px' });
    });
  });
})();

/* Home showcase: three sofas rotate, text and photo change together */
(function () {
  var box = document.getElementById('spot');
  if (!box) return;
  var slides = box.querySelectorAll('.spot-slide'), dots = box.querySelectorAll('.spot-dot'), cur = 0, t = null;
  if (slides.length < 2) return;
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function show(i) {
    cur = (i + slides.length) % slides.length;
    slides.forEach(function (s, k) { s.classList.toggle('is-on', k === cur); });
    dots.forEach(function (d) { d.classList.remove('is-on'); });
    void box.offsetWidth;
    if (dots[cur]) dots[cur].classList.add('is-on');
    play();
  }
  function stop() { clearTimeout(t); t = null; }
  function play() { stop(); if (!calm) t = setTimeout(function () { show(cur + 1); }, 5500); }
  dots.forEach(function (d) { d.addEventListener('click', function () { show(+d.dataset.i); }); });
  box.addEventListener('mouseenter', stop);
  box.addEventListener('mouseleave', function () { show(cur); });
  box.addEventListener('focusin', stop);
  play();
})();

/* Nav "Connect" dropdown (Instagram, WhatsApp, Email ...) */
(function () {
  var btn = document.getElementById('connect-btn'), panel = document.getElementById('connect-panel');
  if (!btn || !panel) return;
  function set(open) { panel.classList.toggle('hidden', !open); btn.setAttribute('aria-expanded', open ? 'true' : 'false'); }
  btn.addEventListener('click', function (e) { e.stopPropagation(); set(panel.classList.contains('hidden')); });
  document.addEventListener('click', function (e) { if (!panel.contains(e.target)) set(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { set(false); btn.focus(); } });
})();
