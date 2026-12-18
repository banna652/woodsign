/* Loading feedback: top progress bar on navigation, spinner on submitted forms */
(function () {
  var bar = document.createElement('div');
  bar.id = 'navbar';
  document.body.appendChild(bar);
  function start() { bar.className = ''; void bar.offsetWidth; bar.className = 'run'; }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if ((a.target && a.target !== '_self') || a.hasAttribute('download')) return;
    var raw = a.getAttribute('href') || '';
    if (/^(mailto:|tel:|javascript:|#)/i.test(raw)) return;
    var u = new URL(a.href, location.href);
    if (u.origin !== location.origin) return;
    if (u.pathname === location.pathname && u.search === location.search && u.hash) return;
    start();
  });
  document.addEventListener('submit', function (e) {
    var f = e.target;
    if (e.defaultPrevented || f.classList.contains('enq') || f.hasAttribute('data-no-spinner')) return;
    start();
    if ((f.method || '').toLowerCase() !== 'post') return;
    var b = f.querySelector('button:not([type=button])');
    if (b && !b.disabled) setTimeout(function () { b.dataset.label = b.innerHTML; b.disabled = true; b.innerHTML = '<span class="spin"></span>Please wait\u2026'; }, 0);
  });
  window.addEventListener('pageshow', function () {
    bar.className = '';
    document.querySelectorAll('button[data-label]').forEach(function (b) { b.disabled = false; b.innerHTML = b.dataset.label; delete b.dataset.label; });
  });
})();
