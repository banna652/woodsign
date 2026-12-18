/* Admin helpers: toast messages and no-reload status changes */
(function () {
  function toast(msg, err) {
    var t = document.createElement('div');
    t.textContent = msg; t.setAttribute('role', 'status');
    t.className = 'fixed bottom-4 right-4 z-[150] rounded-lg px-4 py-2 text-sm text-white shadow-lg ' + (err ? 'bg-red-700' : 'bg-walnut');
    document.body.appendChild(t);
    setTimeout(function () { t.style.transition = 'opacity .4s'; t.style.opacity = '0'; setTimeout(function () { t.remove(); }, 450); }, 2200);
  }
  function bump(chip, d) {
    if (!chip) return;
    chip.textContent = chip.textContent.replace(/\((\d+)\)/, function (m, n) { return '(' + Math.max(0, +n + d) + ')'; });
  }
  document.addEventListener('change', function (e) {
    var sel = e.target;
    if (!sel.matches || !sel.matches('.st-form select')) return;
    var f = sel.closest('form'), prev = sel.dataset.prev || '', fd = new FormData(f);
    sel.disabled = true;
    fetch(f.getAttribute('action') || location.href, { method: 'POST', body: fd, credentials: 'same-origin', headers: { 'X-Requested-With': 'XMLHttpRequest' } })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (!j.ok) throw new Error('fail');
        sel.className = sel.className.replace(/\bst-\w+/, 'st-' + j.status); sel.dataset.prev = j.status;
        document.querySelectorAll('[data-enq="' + f.querySelector('[name=id]').value + '"],[data-card="' + f.querySelector('[name=id]').value + '"]')
          .forEach(function (row) { row.classList.toggle('is-new', j.status === 'new'); });
        bump(document.querySelector('[data-chip="' + prev + '"]'), -1);
        bump(document.querySelector('[data-chip="' + j.status + '"]'), 1);
        toast('Status changed to ' + j.label);
      })
      .catch(function () { sel.value = prev; toast('Could not update. Please try again.', true); })
      .then(function () { sel.disabled = false; });
  });
})();
