/* explain-anything landing: theme, language menu, full-screen mobile menu, copy button, GitHub stars,
   reveal on scroll, section tracking, and the pixel gopher running over the footer wordmark */
(function () {
  var root = document.documentElement;
  var L = {};
  try { L = JSON.parse(root.getAttribute('data-i18n') || '{}'); } catch (e) {}
  function tr(k, d) { return L[k] || d; }
  var SVG = '<svg class="i" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">';
  var ICON = {
    moon: SVG + '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>',
    sun: SVG + '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>',
    menu: SVG + '<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/></svg>',
    x: SVG + '<path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg>',
    copy: SVG + '<rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg>',
    check: SVG + '<path d="M20 6 9 17l-5-5"/></svg>'
  };

  // ---- Theme ----
  function isDark() {
    var t = root.getAttribute('data-theme');
    return t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  }
  function syncTheme() {
    var b = document.getElementById('theme-toggle');
    if (!b) return;
    b.innerHTML = isDark() ? ICON.sun : ICON.moon;
    b.setAttribute('aria-label', isDark() ? tr('light', 'Switch to light theme') : tr('dark', 'Switch to dark theme'));
  }

  // ---- Mobile menu (full screen) ----
  var burger = document.querySelector('[data-burger]');
  var mnav = document.getElementById('mnav');
  function setNav(open) {
    if (!burger || !mnav) return;
    mnav.hidden = !open;
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    burger.setAttribute('aria-label', open ? tr('close', 'Close menu') : tr('open', 'Open menu'));
    burger.innerHTML = open ? ICON.x : ICON.menu;
  }

  // ---- Language menu ----
  function closeMenus() {
    document.querySelectorAll('[data-menu]').forEach(function (m) {
      m.querySelector('.p-menu-list').hidden = true;
      m.querySelector('[data-menu-btn]').setAttribute('aria-expanded', 'false');
    });
  }

  // ---- Copy ----
  function copy(btn) {
    var el = document.querySelector(btn.getAttribute('data-copy'));
    if (!el) return;
    var text = el.textContent.trim();
    var done = function () {
      btn.setAttribute('data-done', '');
      btn.innerHTML = ICON.check + tr('copied', 'Copied');
      setTimeout(function () { btn.removeAttribute('data-done'); btn.innerHTML = ICON.copy + tr('copy', 'Copy'); }, 1800);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done, function () {});
    } else {
      var r = document.createRange(); r.selectNodeContents(el);
      var s = getSelection(); s.removeAllRanges(); s.addRange(r);
      try { if (document.execCommand('copy')) done(); } catch (err) {}
      s.removeAllRanges();
    }
  }

  document.addEventListener('click', function (e) {
    if (e.target.closest('#theme-toggle')) {
      var next = isDark() ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('site-theme', next); } catch (err) {}
      syncTheme();
      return;
    }
    var cb = e.target.closest('[data-copy]');
    if (cb) { copy(cb); return; }
    if (e.target.closest('[data-burger]')) { setNav(mnav.hidden); return; }
    if (mnav && !mnav.hidden && e.target.closest('#mnav a')) setNav(false);
    var btn = e.target.closest('[data-menu-btn]');
    if (btn) {
      var list = btn.closest('[data-menu]').querySelector('.p-menu-list');
      var open = list.hidden;
      closeMenus();
      list.hidden = !open;
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (open) { var cur = list.querySelector('[aria-checked="true"]') || list.querySelector('a'); if (cur) cur.focus(); }
      return;
    }
    if (!e.target.closest('.p-menu-list')) closeMenus();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var open = document.querySelector('.p-menu-list:not([hidden])');
    if (open) { closeMenus(); open.parentNode.querySelector('[data-menu-btn]').focus(); }
    if (mnav && !mnav.hidden) { setNav(false); burger.focus(); }
  });
  matchMedia('(min-width: 1081px)').addEventListener('change', function (m) { if (m.matches) setNav(false); });

  // ---- GitHub stars: live, cached for an hour; on failure the built-in number stays ----
  function stars() {
    var el = document.querySelector('[data-stars]');
    if (!el || !window.fetch) return;
    function show(n) { el.textContent = n >= 1000 ? (n / 1000).toFixed(n >= 10000 ? 0 : 1).replace('.0', '') + 'k' : String(n); }
    try {
      var c = JSON.parse(localStorage.getItem('gh-stars') || 'null');
      if (c && Date.now() - c.t < 36e5) { if (typeof c.n === 'number') show(c.n); return; }
    } catch (e) {}
    function skip() { try { localStorage.setItem('gh-stars', JSON.stringify({ n: null, t: Date.now() })); } catch (e) {} }
    fetch('https://api.github.com/repos/' + el.getAttribute('data-repo')).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      if (!d || typeof d.stargazers_count !== 'number') return skip(); // e.g. rate limited: keep the built-in number, retry in an hour
      show(d.stargazers_count);
      try { localStorage.setItem('gh-stars', JSON.stringify({ n: d.stargazers_count, t: Date.now() })); } catch (e) {}
    }).catch(function () {});
  }

  // ---- Reveal on scroll ----
  function reveal() {
    var els = document.querySelectorAll('.reveal');
    if (!('IntersectionObserver' in window)) { els.forEach(function (el) { el.classList.add('is-in'); }); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    els.forEach(function (el) { io.observe(el); });
  }

  // ---- Section tracking: active link in the top nav ----
  function spy() {
    if (!('IntersectionObserver' in window)) return;
    var links = Array.prototype.slice.call(document.querySelectorAll('.bs-topnav a[href^="#"]'));
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (l) {
          if (l.getAttribute('href') === '#' + en.target.id) l.setAttribute('aria-current', 'true');
          else l.removeAttribute('aria-current');
        });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    links.forEach(function (l) { var s = document.querySelector(l.getAttribute('href')); if (s) io.observe(s); });
  }

  // ---- Pixel gopher on the footer wordmark (idea from go.mypursae.com) ----
  function gopher() {
    var wm = document.getElementById('wordmark'), track = wm && wm.querySelector('.g-wm');
    if (!track || !wm.animate) return;
    var frag = document.createDocumentFragment();
    Array.prototype.slice.call(track.childNodes).forEach(function (n) {
      var go = n.nodeType === 1 && n.classList.contains('is-go');
      Array.from(n.textContent).forEach(function (ch) {
        var s = document.createElement('span'); s.textContent = ch;
        if (ch.trim()) s.setAttribute('data-l', '');
        if (go) s.className = 'is-go';
        frag.appendChild(s);
      });
    });
    track.textContent = ''; track.appendChild(frag);
    var runner = document.createElement('div'), cv = document.createElement('canvas');
    runner.className = 'g-gopher'; runner.setAttribute('aria-hidden', 'true');
    cv.width = 12; cv.height = 14; runner.appendChild(cv); wm.appendChild(runner);
    var reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    var ctx = cv.getContext('2d'), frame = 0, sheet = new Image();
    sheet.onload = function () {
      (function tick() {
        ctx.clearRect(0, 0, 12, 14); ctx.drawImage(sheet, frame * 12, 0, 12, 14, 0, 0, 12, 14);
        if (!reduced && !document.hidden) frame = (frame + 1) % 8;
        if (!reduced) setTimeout(tick, 100);
      })();
    };
    sheet.src = wm.getAttribute('data-sprite');
    var anim, at = 0;
    function measure() {
      if (anim) { at = Number(anim.currentTime) || 0; anim.cancel(); }
      var c = document.createElement('canvas').getContext('2d'); if (!c) return;
      var box = wm.getBoundingClientRect(), st = getComputedStyle(track), maxX = wm.clientWidth;
      c.font = st.fontWeight + ' ' + st.fontSize + ' ' + st.fontFamily;
      var m = c.measureText('Mg');
      var surf = Array.prototype.map.call(track.querySelectorAll('[data-l]'), function (l) {
        var b = l.getBoundingClientRect(), g = c.measureText(l.textContent);
        var base = (b.height - m.fontBoundingBoxAscent - m.fontBoundingBoxDescent) / 2 + m.fontBoundingBoxAscent;
        return { x: b.left - box.left + b.width / 2, y: b.top - box.top + base - g.actualBoundingBoxAscent, w: b.width };
      }).filter(function (s) { return s.x + s.w / 2 <= maxX; });
      var w = runner.offsetWidth, h = runner.offsetHeight, kf = [];
      if (!w || surf.length < 2) return;
      // the sprite faces left: flip it (scaleX -1) while running right
      function pose(x, y, dir, sq) { sq = sq || 1; kf.push({ transform: 'translate(' + (x - w / 2) + 'px,' + (y - h) + 'px) scale(' + (-dir * (2 - sq)) + ',' + sq + ')' }); }
      function pass(list, dir) {
        list.forEach(function (s, i) {
          var a = s.x - dir * s.w * 0.18, b = s.x + dir * s.w * 0.18, n = list[i + 1];
          pose(a, s.y, dir); pose(b, s.y, dir);
          if (!n) return;
          var e = n.x - dir * n.w * 0.18, lift = Math.max(h * 0.45, Math.abs(n.y - s.y) * 0.6);
          for (var k = 1; k <= 6; k++) { var p = k / 6; pose(b + (e - b) * p, s.y + (n.y - s.y) * p - 4 * lift * p * (1 - p), dir, k === 6 ? 0.88 : 1); }
        });
      }
      pass(surf, 1); pass(surf.slice().reverse(), -1);
      var dur = 2600 * surf.length;
      anim = runner.animate(kf, { duration: dur, iterations: Infinity });
      if (reduced) { anim.currentTime = 0; anim.pause(); }
      else { anim.currentTime = at % dur; if (document.hidden) anim.pause(); }
    }
    if ('ResizeObserver' in window) new ResizeObserver(measure).observe(wm); else measure();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(measure);
    document.addEventListener('visibilitychange', function () {
      if (!anim || reduced) return;
      if (document.hidden) anim.pause(); else anim.play();
    });
  }

  syncTheme(); reveal(); spy(); stars(); gopher();
})();
