/* Fixed-frame image cropper for admin uploads (uses Cropper.js).
   Add data-crop, data-w, data-h to a file input. The frame cannot be resized,
   the admin can only move and zoom the photo inside it. */
(function () {
  if (!window.Cropper) return;
  var modal, stage, img, zoom, count, title, hint, st = null, cropper = null, minRatio = 1;

  function build() {
    modal = document.createElement('div');
    modal.className = 'fixed inset-0 z-[100] hidden items-center justify-center bg-black/70 p-3';
    modal.innerHTML =
      '<div class="max-h-full w-full max-w-2xl overflow-auto rounded-xl bg-white p-4 shadow-xl" role="dialog" aria-modal="true">' +
      '<div class="flex items-center justify-between"><h2 class="font-semibold" data-r="title">Crop image</h2><span class="text-xs text-stone-500" data-r="count"></span></div>' +
      '<p class="mt-1 text-xs text-stone-500" data-r="hint"></p>' +
      '<div data-r="stage" class="mx-auto mt-3 overflow-hidden rounded bg-stone-200"><img data-r="img" alt="" class="block max-w-full"></div>' +
      '<div class="mt-3 flex items-center gap-3"><button type="button" data-r="out" class="no-spin h-9 w-9 rounded-full border border-stone-300 text-lg" aria-label="Zoom out">&minus;</button>' +
      '<input type="range" data-r="zoom" min="0" max="100" value="0" class="flex-1" aria-label="Zoom">' +
      '<button type="button" data-r="in" class="h-9 w-9 rounded-full border border-stone-300 text-lg" aria-label="Zoom in">+</button>' +
      '<button type="button" data-r="reset" class="rounded-lg border border-stone-300 px-3 py-1.5 text-sm">Reset</button></div>' +
      '<div class="mt-4 flex justify-end gap-2"><button type="button" data-r="cancel" class="rounded-lg border border-stone-300 px-4 py-2 text-sm">Cancel</button>' +
      '<button type="button" data-r="ok" class="rounded-lg bg-walnut px-4 py-2 text-sm text-white">Use this crop</button></div></div>';
    document.body.appendChild(modal);
    function r(n) { return modal.querySelector('[data-r=' + n + ']'); }
    stage = r('stage'); img = r('img'); zoom = r('zoom'); count = r('count'); title = r('title'); hint = r('hint');
    zoom.addEventListener('input', function () { if (cropper) cropper.zoomTo(minRatio * (1 + 3 * zoom.value / 100)); });
    r('in').addEventListener('click', function () { zoom.value = Math.min(100, +zoom.value + 10); zoom.dispatchEvent(new Event('input')); });
    r('out').addEventListener('click', function () { zoom.value = Math.max(0, +zoom.value - 10); zoom.dispatchEvent(new Event('input')); });
    r('reset').addEventListener('click', function () { if (cropper) { cropper.reset(); fit(); } });
    r('cancel').addEventListener('click', cancel);
    r('ok').addEventListener('click', accept);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && st) cancel(); });
  }

  /* Make the crop box exactly the fixed frame (the whole stage) and let the photo
     cover it, so the admin always crops the full preset ratio, never a smaller box. */
  function fit() {
    if (!cropper) return;
    var cd = cropper.getContainerData(), id = cropper.getImageData();
    minRatio = Math.max(cd.width / id.naturalWidth, cd.height / id.naturalHeight);
    cropper.setCropBoxData({ left: 0, top: 0, width: cd.width, height: cd.height });
    cropper.zoomTo(minRatio);
    var c = cropper.getCanvasData();
    cropper.setCanvasData({ left: (cd.width - c.width) / 2, top: (cd.height - c.height) / 2 });
    zoom.value = 0;
  }

  function close() {
    if (cropper) { cropper.destroy(); cropper = null; }
    if (img.src) URL.revokeObjectURL(img.src);
    modal.classList.add('hidden'); modal.classList.remove('flex'); document.body.style.overflow = '';
    st = null;
  }
  function cancel() { if (st) { st.inp.value = ''; clearPreview(st.inp); } close(); }

  function clearPreview(inp) { var p = inp.parentNode.querySelector('.crop-preview'); if (p) p.remove(); }

  function load() {
    var f = st.files[st.i];
    count.textContent = st.files.length > 1 ? 'Photo ' + (st.i + 1) + ' of ' + st.files.length : '';
    if (cropper) { cropper.destroy(); cropper = null; }
    img.onload = function () {
      img.onload = null;
      cropper = new Cropper(img, {
        aspectRatio: st.w / st.h, viewMode: 3, dragMode: 'move', autoCropArea: 1, background: false,
        cropBoxMovable: false, cropBoxResizable: false, toggleDragModeOnDblclick: false, guides: true,
        center: false, highlight: false, responsive: true, restore: false,
        ready: fit,
        zoom: function (e) {
          var max = minRatio * 4;
          if (e.detail.ratio > max + 0.001) { e.preventDefault(); return; }
          zoom.value = Math.max(0, Math.min(100, ((e.detail.ratio / minRatio) - 1) / 3 * 100));
        }
      });
    };
    img.onerror = function () { alert('This photo could not be opened. Please choose a JPG or PNG image.'); cancel(); };
    img.src = URL.createObjectURL(f);
  }

  function accept() {
    if (!cropper) return;
    var c = cropper.getCroppedCanvas({ width: st.w, height: st.h, fillColor: '#fff', imageSmoothingQuality: 'high' });
    var name = (st.files[st.i].name || 'photo').replace(/\.[^.]+$/, '') + '.jpg';
    c.toBlob(function (blob) {
      st.out.push(new File([blob], name, { type: 'image/jpeg' }));
      st.i++;
      if (st.i < st.files.length) { load(); return; }
      finish();
    }, 'image/jpeg', 0.86);
  }

  function finish() {
    var dt = new DataTransfer();
    st.out.forEach(function (f) { dt.items.add(f); });
    var inp = st.inp; inp._busy = true; inp.files = dt.files; inp._busy = false;
    clearPreview(inp);
    var p = document.createElement('div');
    p.className = 'crop-preview mt-2 flex flex-wrap items-center gap-2';
    st.out.forEach(function (f) { var i = document.createElement('img'); i.src = URL.createObjectURL(f); i.alt = ''; i.className = 'h-16 rounded border border-stone-300 object-cover'; i.style.aspectRatio = st.w + '/' + st.h; p.appendChild(i); });
    var t = document.createElement('span');
    t.className = 'text-xs text-stone-500'; t.textContent = 'Cropped to ' + st.w + ' \u00d7 ' + st.h + ' px. Ready to save.';
    p.appendChild(t); inp.parentNode.appendChild(p);
    close();
  }

  document.addEventListener('change', function (e) {
    var inp = e.target;
    if (!inp.matches || !inp.matches('input[type=file][data-crop]') || inp._busy) return;
    var files = [].slice.call(inp.files).filter(function (f) { return /^image\//.test(f.type); });
    if (!files.length) return;
    if (!modal) build();
    var w = +inp.dataset.w, h = +inp.dataset.h;
    st = { inp: inp, files: files, i: 0, out: [], w: w, h: h };
    title.textContent = 'Crop image (' + inp.dataset.crop + ')';
    hint.textContent = 'Drag the photo to move it. Use the slider to make it bigger or smaller. The frame is fixed at ' + w + ' \u00d7 ' + h + ' px.';
    stage.style.aspectRatio = w + ' / ' + h;
    stage.style.width = 'min(100%, ' + (58 * w / h).toFixed(1) + 'vh)';
    modal.classList.remove('hidden'); modal.classList.add('flex'); document.body.style.overflow = 'hidden';
    load();
  });
})();
