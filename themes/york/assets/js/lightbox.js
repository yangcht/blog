/* Full-screen photo viewer for album grids. No dependencies.
   Click a photo to open; ←/→ or swipe to move; Esc, × or a click outside the photo to close.
   The address bar gets #photo-N so a single photo can be linked to. */
(function () {
  var grid = document.querySelector('[data-album]');
  if (!grid) return;
  var links = Array.prototype.slice.call(document.querySelectorAll('[data-album] a.photo-link'));
  if (!links.length) return;

  var box = document.createElement('div');
  box.className = 'lightbox';
  box.hidden = true;
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-modal', 'true');
  box.setAttribute('aria-label', '照片 · Photo viewer');
  box.innerHTML =
    '<div class="lightbox-stage">' +
      '<img class="lightbox-img" alt="">' +
      '<button type="button" class="lightbox-prev" aria-label="上一张 · Previous photo">‹</button>' +
      '<button type="button" class="lightbox-next" aria-label="下一张 · Next photo">›</button>' +
    '</div>' +
    '<div class="lightbox-bar"><p class="lightbox-caption" aria-live="polite"></p><span class="lightbox-count"></span></div>' +
    '<button type="button" class="lightbox-close" aria-label="关闭 · Close">×</button>';
  document.body.appendChild(box);

  var img = box.querySelector('.lightbox-img');
  var caption = box.querySelector('.lightbox-caption');
  var count = box.querySelector('.lightbox-count');
  var closeBtn = box.querySelector('.lightbox-close');
  var current = -1;
  var opener = null;

  function preload(i) {
    if (i >= 0 && i < links.length) { new Image().src = links[i].href; }
  }

  function show(i) {
    current = (i + links.length) % links.length;
    var a = links[current];
    var text = a.getAttribute('data-caption') || '';
    img.src = a.href;
    img.alt = text || a.querySelector('img').alt;
    caption.textContent = text;
    caption.hidden = !text;
    count.textContent = (current + 1) + ' / ' + links.length;
    if (history.replaceState) history.replaceState(null, '', '#photo-' + (current + 1));
    preload(current + 1);
    preload(current - 1);
  }

  function open(i) {
    opener = document.activeElement;
    box.hidden = false;
    document.documentElement.classList.add('lightbox-open');
    show(i);
    closeBtn.focus();
  }

  function close() {
    box.hidden = true;
    document.documentElement.classList.remove('lightbox-open');
    if (history.replaceState) history.replaceState(null, '', location.pathname + location.search);
    if (opener && opener.focus) opener.focus();
  }

  links.forEach(function (a, i) {
    a.addEventListener('click', function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
      e.preventDefault();
      open(i);
    });
  });
  box.querySelector('.lightbox-prev').addEventListener('click', function () { show(current - 1); });
  box.querySelector('.lightbox-next').addEventListener('click', function () { show(current + 1); });
  closeBtn.addEventListener('click', close);
  box.addEventListener('click', function (e) {
    if (e.target === box || e.target.classList.contains('lightbox-stage')) close();
  });

  document.addEventListener('keydown', function (e) {
    if (box.hidden) return;
    if (e.key === 'Escape') { close(); }
    else if (e.key === 'ArrowLeft') { show(current - 1); }
    else if (e.key === 'ArrowRight') { show(current + 1); }
    else if (e.key === 'Tab') {
      var buttons = box.querySelectorAll('button');
      var first = buttons[0], last = buttons[buttons.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  var startX = null, startY = null;
  box.addEventListener('touchstart', function (e) {
    startX = e.touches[0].clientX; startY = e.touches[0].clientY;
  }, { passive: true });
  box.addEventListener('touchend', function (e) {
    if (startX === null) return;
    var dx = e.changedTouches[0].clientX - startX;
    var dy = e.changedTouches[0].clientY - startY;
    if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) show(current + (dx < 0 ? 1 : -1));
    startX = startY = null;
  });

  var m = /^#photo-(\d+)$/.exec(location.hash);
  if (m) {
    var n = parseInt(m[1], 10) - 1;
    if (n >= 0 && n < links.length) open(n);
  }
})();
