/* explain-anything video engine: window.seek(t) draws the frame at t seconds, deterministically.
   Scene timings come from window.SB (written by make_video.py); audio events in make_video.py use the same offsets. */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var cl = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };
  var p = function (t, a, b) { return cl((t - a) / (b - a)); };
  var eo = function (x) { return 1 - Math.pow(1 - x, 3); };
  var eio = function (x) { return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
  var bo = function (x) { var c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  var lerp = function (a, b, k) { return a + (b - a) * k; };
  var SB = window.SB, SC = SB.scenes, stage = $('#stage');
  var HOLD = { ivFade: .68, ivDrop: .8, gRise: .78 };
  var anims = [], logo = $('#logo'), LW = 0;

  function rise(el, k, dy) { if (!el) return; var e = eo(k); el.style.opacity = e; el.style.transform = 'translateY(' + ((1 - e) * (dy || 40)) + 'px)'; }
  function layerOf(s) { return $('#s' + s.i); }
  // numbers inside a string count up (or from data-from down/up) as k goes 0..1
  function tween(str, k, from) {
    var i = 0, F = from ? String(from).match(/\d[\d,]*(\.\d+)?/g) : null;
    return String(str).replace(/\d[\d,]*(\.\d+)?/g, function (m) {
      var dec = (m.split('.')[1] || '').length, to = parseFloat(m.replace(/,/g, '')), f0 = F && F[i] ? parseFloat(F[i].replace(/,/g, '')) : 0; i++;
      var v = f0 + (to - f0) * k;
      return m.indexOf(',') >= 0 ? Math.round(v).toLocaleString('en-US') : v.toFixed(dec);
    });
  }
  function wipe(el, kind, k) {
    k = eio(k);
    if (kind === 'up') el.style.clipPath = 'inset(' + ((1 - k) * 100) + '% 0 0 0)';
    else if (kind === 'right') el.style.clipPath = 'inset(0 ' + ((1 - k) * 100) + '% 0 0)';
    else if (kind === 'circle') el.style.clipPath = 'circle(' + (k * 2300) + 'px at 960px 556px)';
    else el.style.clipPath = 'inset(0 0 0 ' + ((1 - k) * 100) + '%)';
  }

  var R = {};
  R.intro = function (el, lt, s) {
    $$('.hair', el).forEach(function (h, i) {
      var k = eio(p(lt, .1 + i * .12, 1.1 + i * .12)), out = 1 - p(lt, s.dur - 1.1, s.dur - .5);
      h.style.transform = (h.classList.contains('h') ? 'scaleX(' : 'scaleY(') + k + ')'; h.style.opacity = out;
    });
    var ty = $('.typed', el), txt = ty.getAttribute('data-text');
    ty.textContent = txt.slice(0, Math.round(p(lt, .45, 1.35) * txt.length));
    $('.tag', el).style.opacity = 1 - p(lt, s.dur - 1.2, s.dur - .7);
    $('.cur', el).style.opacity = (lt > 1.35 && Math.floor(lt * 2.6) % 2) ? 0 : 1;
    var sub = $('.sub', el); rise(sub, p(lt, 2.9, 3.6), 30); sub.style.opacity = eo(p(lt, 2.9, 3.6)) * (1 - p(lt, s.dur - 1.2, s.dur - .7));
  };
  R.hero = function (el, lt) {
    rise($('.eyebrow', el), p(lt, .6, 1.1), 20);
    $$('h1 .w', el).forEach(function (w, i) { rise(w, p(lt, .8 + i * .085, 1.35 + i * .085), 70); });
    rise($('.lead', el), p(lt, 2.1, 2.8), 30);
    $('.panel', el).style.clipPath = 'inset(0 0 0 ' + ((1 - eio(p(lt, .3, 1.2))) * 100) + '%)';
    $('.artwrap', el).style.transform = 'scale(' + (1 + p(lt, .5, 8) * .07) + ')';
  };
  R.chips = function (el, lt, s) {
    var D = s.dur, fly = eio(p(lt, D - 2.1, D - 1.3)), hd = 1 - p(lt, D - 2.2, D - 1.8);
    rise($('.eyebrow', el), p(lt, .5, .9), 20); $('.eyebrow', el).style.opacity = eo(p(lt, .5, .9)) * hd;
    rise($('h2', el), p(lt, .6, 1.1), 40); $('h2', el).style.opacity = eo(p(lt, .6, 1.1)) * hd;
    $$('.chip', el).forEach(function (c, i) {
      var k = p(lt, 1.0 + i * .11, 1.45 + i * .11), e = bo(k);
      var cx = c.offsetLeft + c.offsetWidth / 2 + 120, cy = c.offsetTop + c.offsetHeight / 2 + 360;
      c.style.opacity = cl(k * 2) * (1 - p(lt, D - 1.45, D - 1.1));
      c.style.transform = 'translate(' + ((960 - cx) * fly) + 'px,' + ((556 - cy) * fly) + 'px) scale(' + ((.7 + .3 * e) * (1 - .75 * fly)) + ')';
      var b = $('[data-count]', c), v = b.getAttribute('data-count');
      if (v) b.textContent = tween(v, eo(p(lt, 1.3 + i * .11, 2.5 + i * .11)));
    });
    var cube = $('.cube', el), ck = p(lt, D - 1.25, D - .7);
    cube.style.opacity = ck > 0 ? 1 : 0;
    cube.style.transform = 'scale(' + bo(ck) + ') rotate(' + ((1 - eo(ck)) * -45) + 'deg)';
    var ring = $('.ring', el), rk = p(lt, D - .8, D - .1); ring.style.transform = 'scale(' + (1 + rk * .8) + ')'; ring.style.opacity = rk > 0 ? 1 - rk : 0;
  };
  R.steps = function (el, lt, s) {
    var per = s.per, n = s.n, panels = $$('.st-panel', el), texts = $$('.st-text', el), bars = $$('.prog i', el);
    panels.forEach(function (pn, i) {
      var ts = .4 + i * per, k = i === 0 ? 1 : eio(p(lt, ts - .15, ts + .45));
      pn.style.transform = 'translateY(' + ((1 - k) * 100) + '%)';
      pn.querySelector('.artwrap').style.transform = 'scale(' + (1 + .06 * p(lt, ts - .2, ts + per + .5)) + ')';
    });
    texts.forEach(function (tx, i) {
      var ts = .4 + i * per, te = ts + per;
      tx.style.visibility = (lt >= ts - .05 && lt <= te + .05) ? 'visible' : 'hidden';
      var out = i < n - 1 ? eio(p(lt, te - .35, te)) : 0;
      Array.prototype.forEach.call(tx.children, function (ch, j) {
        var k = eo(p(lt, ts + .05 + j * .08, ts + .55 + j * .08));
        ch.style.opacity = k * (1 - out); ch.style.transform = 'translateY(' + ((1 - k) * 50 - out * 40) + 'px)';
      });
      bars[i].style.width = (p(lt, ts, te) * 100) + '%';
    });
  };
  R.compare = function (el, lt, s) {
    var per = s.per, n = s.n, G = .4 + n * per, gk = s.grid ? 1 : 0;
    var left = $('.cp-left', el); left.style.opacity = gk ? 1 - p(lt, G - .45, G - .1) : 1;
    rise($('.cp-left > .eyebrow', el), p(lt, .1, .5), 20);
    $$('.cp-text', el).forEach(function (tx, k) {
      var ts = .4 + k * per, te = ts + per, last = k === n - 1;
      tx.style.visibility = (lt >= ts - .05 && lt <= te + .05) ? 'visible' : 'hidden';
      var out = !last ? eio(p(lt, te - .4, te - .05)) : 0;
      Array.prototype.forEach.call(tx.children, function (ch, j) {
        var kk = eo(p(lt, ts + .05 + j * .08, ts + .55 + j * .08));
        ch.style.opacity = kk * (1 - out); ch.style.transform = 'translateY(' + ((1 - kk) * 50 - out * 40) + 'px)';
      });
    });
    $$('.cp-list div', el).forEach(function (d, k) {
      var ts = .4 + k * per; d.classList.toggle('on', lt >= ts - .1 && lt < ts + per);
      d.querySelector('i').style.width = (p(lt, ts, ts + per) * 100) + '%';
    });
    $$('.cp-card', el).forEach(function (c, k) {
      var ts = .4 + k * per, te = ts + per, last = k === n - 1;
      var vis = lt >= ts - .5 && (last ? lt <= G + .3 : lt <= te + .2);
      c.style.visibility = vis ? 'visible' : 'hidden'; if (!vis) return;
      var inK = k === 0 ? eio(p(lt, -.1, .55)) : eio(p(lt, ts - .45, ts + .15));
      var outK = !last ? eio(p(lt, te - .45, te + .15)) : 0, g = last && gk ? eio(p(lt, G - .4, G + .15)) : 0;
      c.style.transform = 'translateX(' + ((1 - inK) * 1300 - outK * 1900) + 'px) rotate(' + ((1 - inK) * 3 - outK * 3) + 'deg) scale(' + (1 - .35 * g) + ')';
      c.style.opacity = 1 - g;
      var sw = eio(p(lt, ts + 1.3, ts + 2.1)), bi = $('.cp-before img', c);
      $('.cp-before', c).style.clipPath = 'inset(0 0 0 ' + (sw * 100) + '%)';
      bi.style.transform = 'scale(' + (1 + .04 * p(lt, ts, ts + 1.3)) + ')';
      var swp = $('.cp-sweep', c); swp.style.left = (sw * 100) + '%'; swp.style.opacity = sw > 0 && sw < 1 ? 1 : 0;
      $$('.cp-cube', c).forEach(function (cb, j) {
        var kk = p(lt, ts + 1.3 + j * .06, ts + 2.25 + j * .06), on = kk > 0 && kk < 1, a = Math.sin(kk * Math.PI);
        cb.style.opacity = on ? a : 0;
        cb.style.transform = 'translate(' + (sw * 1160 - 22 + Math.sin(j * 2.3) * 36 + kk * 60) + 'px,' + (40 + j * 112 - kk * 70) + 'px) rotate(' + (kk * 120 - 30) + 'deg) scale(' + (.5 + .7 * a) + ')';
      });
      $('.t0', c).style.opacity = 1 - p(lt, ts + 1.3, ts + 1.6);
      var tk = p(lt, ts + 1.95, ts + 2.35); $('.t1', c).style.opacity = tk > 0 ? 1 : 0; $('.t1', c).style.transform = 'scale(' + bo(tk) + ')';
      $('.u0', c).style.opacity = 1 - sw; $('.u1', c).style.opacity = sw;
      var a = $('.cp-after', c), maxS = Math.max(0, Math.min(a.offsetHeight - 725, 1500));
      a.style.transform = 'translateY(' + (-eio(p(lt, ts + 2.4, te - .3)) * maxS) + 'px)';
    });
    var gr = $('.cp-grid', el);
    if (gr) {
      gr.style.visibility = lt >= G - .2 ? 'visible' : 'hidden';
      rise($('h2', gr), p(lt, G - .05, G + .45), 40);
      $$('.cp-tile', gr).forEach(function (t, k) {
        var kk = p(lt, G + .05 + k * .1, G + .6 + k * .1), b = bo(kk);
        t.style.opacity = eo(cl(kk * 1.6)); t.style.transform = 'translateY(' + ((1 - b) * 140) + 'px) scale(' + (.88 + .12 * b) + ') rotate(' + ((1 - eo(kk)) * (k % 2 ? 3 : -3)) + 'deg)';
        t.style.transformOrigin = '50% 100%';
      });
    }
  };
  R.stats = function (el, lt) {
    rise($('.head', el), p(lt, .4, .9), 30);
    $$('.pcard', el).forEach(function (c, i) {
      var k = eo(p(lt, .6 + i * .3, 1.3 + i * .3)); c.style.opacity = k; c.style.transform = 'translateY(' + ((1 - k) * 160) + 'px)';
      var n = $('.num', c); n.textContent = tween(n.getAttribute('data-to'), eo(p(lt, 1.6 + i * .6, 3.6 + i * .6)), n.getAttribute('data-from'));
      $('.artwrap', c).style.transform = 'scale(' + (1 + .06 * p(lt, .6, 9)) + ')';
    });
  };
  R.terminal = function (el, lt) {
    rise($('.eyebrow', el), p(lt, .5, .9), 20); rise($('h2', el), p(lt, .6, 1.2), 50); rise($('.term', el), p(lt, .8, 1.4), 40);
    var pre = $('.tty', el), lines = JSON.parse(pre.getAttribute('data-lines')), t = 1.1, html = '';
    lines.forEach(function (ln) {
      var typed = ln.charAt(0) === '$', d = typed ? Math.min(1.4, ln.length * .02) : 0;
      if (lt >= t) {
        var s = typed ? ln.slice(0, Math.round(p(lt, t, t + d) * ln.length)) : ln;
        s = s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
        html += (typed ? s.replace(/^\$/, '<span class="p">$</span>') : ln.charAt(0) === '#' ? '<span class="c">' + s + '</span>' : '<span class="ok">' + s + '</span>') + '\n';
      }
      t += typed ? d + .3 : .4;
    });
    pre.innerHTML = html.replace(/\n$/, '') + ((Math.floor(lt * 2.6) % 2) ? '' : '▍');
    $('.artwrap', el).style.transform = 'scale(' + (1 + .05 * p(lt, .2, 7)) + ')';
  };
  R.quote = function (el, lt) {
    rise($('.eyebrow', el), p(lt, .4, .8), 20);
    var ws = $$('.w', el); ws.forEach(function (w, i) { rise(w, p(lt, .6 + i * .12, 1.15 + i * .12), 70); });
    rise($('.by', el), p(lt, .9 + ws.length * .12, 1.4 + ws.length * .12), 20);
    $('.artwrap', el).style.transform = 'scale(' + (1 + .05 * p(lt, .2, 5)) + ')';
  };
  var wmChars = null;
  R.outro = function (el, lt, s) {
    el.style.opacity = eo(p(lt, 0, .4));
    $$('.wm span span', el).forEach(function (c, i) { var k = p(lt, .3 + i * .05, .9 + i * .05); c.style.opacity = eo(k); c.style.transform = 'translateY(' + ((1 - bo(k)) * 220) + 'px)'; });
    rise($('.meta', el), p(lt, 1.3, 1.9), 30);
    if (!wmChars) return;
    var A = 1.5, B = s.dur - .7, n = wmChars.length, r = $('.runner', el) || $('.hopper', el), W = r.offsetWidth, H = r.offsetHeight, x, y, sq = 1;
    if (SB.runner) r.style.backgroundPosition = (-(Math.floor(lt * 12) % 8) * 72) + 'px 0';
    if (lt < A) { x = wmChars[0].x - 140; y = wmChars[0].y; r.style.opacity = p(lt, 1.1, A); }
    else {
      r.style.opacity = 1;
      var u = p(lt, A, B) * (n - 1), j = Math.min(n - 2, Math.floor(u)), q = u - j, a = wmChars[j], b = wmChars[j + 1];
      var lift = Math.max(70, Math.abs(b.y - a.y) * .6 + 50);
      x = lerp(a.x, b.x, q); y = lerp(a.y, b.y, q) - 4 * lift * q * (1 - q);
      if (lt >= B) { x = wmChars[n - 1].x; y = wmChars[n - 1].y; if (SB.runner) r.style.backgroundPosition = '0 0'; }
      sq = (q < .08 || q > .92) && lt < B ? .86 : 1;
    }
    var flip = SB.runner ? -(2 - sq) : (2 - sq);
    r.style.transform = 'translate(' + (x - W / 2) + 'px,' + (y - H + 6) + 'px) scale(' + flip + ',' + sq + ')';
  };

  window.seek = function (t) {
    anims.forEach(function (a) { var lt = Math.max(0, t - a.start); if (a.hold != null) lt = Math.min(lt, a.hold); a.an.currentTime = lt * 1000; });
    var intro = SC[0].type === 'intro' ? SC[0] : null, outro = SC.filter(function (s) { return s.type === 'outro'; })[0];
    SC.forEach(function (s, idx) {
      var el = layerOf(s), lt = t - s.start, next = SC[idx + 1];
      var vis = t >= s.start && t <= s.start + s.dur + (next ? .7 : 0);
      el.style.visibility = vis ? 'visible' : 'hidden';
      if (!vis) return;
      if (idx > 0 && s.type !== 'outro' && s.type !== 'chips') wipe(el, s.wipe, p(lt, -.05, .6));
      if (s.type === 'chips') el.style.clipPath = 'inset(84px 0 0 ' + ((1 - eio(p(lt, -.05, .6))) * 920) + 'px)';
      R[s.type](el, lt, s);
    });
    // logo: centre in the intro, then into the header
    var hs = intro ? intro.start + intro.dur : 0, lk = intro ? eio(p(t, hs - .85, hs + .15)) : 1;
    var ls = lerp(1, 40 / 200, lk);
    logo.style.transform = 'translate(' + lerp((1920 - LW) / 2, 56, lk) + 'px,' + lerp(400, 20, lk) + 'px) scale(' + ls + ')';
    logo.style.opacity = outro ? 1 - p(t, outro.start - .1, outro.start + .3) : 1;
    var img = $('img', logo);
    if (img) { var ik = intro ? p(t, .95, 1.5) : 1; img.style.transform = 'translateY(' + ((1 - bo(ik)) * -160) + 'px) rotate(' + ((1 - eo(ik)) * -18) + 'deg)'; img.style.opacity = eo(intro ? p(t, .95, 1.15) : 1); }
    $$('.ch', logo).forEach(function (c, i) { var k = intro ? p(t, 1.45 + i * .065, 1.95 + i * .065) : 1; c.style.opacity = eo(k); c.style.transform = 'translateY(' + ((1 - bo(k)) * .55) + 'em)'; });
    // header + progress
    var hdr = $('#hdr'), h0 = hs - .6, h1 = outro ? outro.start : SB.dur;
    hdr.style.visibility = t >= h0 && t < h1 + .5 ? 'visible' : 'hidden';
    hdr.style.transform = 'translateY(' + ((1 - eo(p(t, h0, h0 + .7))) * -84 - eio(p(t, h1 - .2, h1 + .4)) * 84) + 'px)';
    var label = ''; SC.forEach(function (s) { if (t >= s.start - .2 && s.type !== 'intro' && s.type !== 'outro') label = s.label || s.eyebrow || label; });
    $('#sec').textContent = label;
    $('#bar').style.width = (p(t, h0, h1) * 1920) + 'px';
  };

  window.ready = (async function () {
    // outro wordmark from the brand
    var wm = $('[data-type=outro] .wm');
    if (wm) {
      var html = '';
      SB.brand.forEach(function (part, k) { Array.from(part).forEach(function (c) { html += '<span class="' + (k === 0 ? 'go' : '') + '">' + (c === ' ' ? '&nbsp;' : c) + '</span>'; }); });
      wm.innerHTML = html;
      if (!SB.runner) {
        var r = $('[data-type=outro] .runner'); r.className = 'hopper';
        r.innerHTML = '<svg viewBox="0 0 54 54" width="54" height="54"><path d="M27 4 50 16 27 28 4 16Z" fill="#fff" stroke="#161615" stroke-width="2" stroke-linejoin="round"/><path d="M4 16 27 28v22L4 38Z" fill="var(--accent)" stroke="#161615" stroke-width="2" stroke-linejoin="round"/><path d="M50 16 27 28v22l23-12Z" fill="#161615" fill-opacity=".55" stroke="#161615" stroke-width="2" stroke-linejoin="round"/></svg>';
      }
    }
    await document.fonts.ready;
    await Promise.all($$('img').map(function (im) { return im.decode().catch(function () {}); }));
    LW = logo.offsetWidth;
    if (wm) {
      // long names: shrink the outro wordmark until it fits inside 1920 - 2*120 px
      wm.parentNode.style.visibility = 'visible';
      var fs = parseFloat(getComputedStyle(wm).fontSize), inner = document.createElement('span');
      inner.style.display = 'inline-block';
      while (wm.firstChild) inner.appendChild(wm.firstChild);
      wm.appendChild(inner);
      while (inner.offsetWidth > 1680 && fs > 80) { fs -= 4; wm.style.fontSize = fs + 'px'; }
      wm.style.top = (330 + (300 - fs) * .45) + 'px';
    }
    if (wm) {
      var box = stage.getBoundingClientRect(), st = getComputedStyle(wm), c = document.createElement('canvas').getContext('2d');
      c.font = st.fontWeight + ' ' + st.fontSize + ' ' + st.fontFamily; var m = c.measureText('Mg');
      wm.parentNode.style.visibility = 'visible';
      wmChars = $$('span span', wm).filter(function (s) { return s.textContent.trim(); }).map(function (s) {
        var b = s.getBoundingClientRect(), g = c.measureText(s.textContent);
        var base = (b.height - m.fontBoundingBoxAscent - m.fontBoundingBoxDescent) / 2 + m.fontBoundingBoxAscent;
        return { x: b.left - box.left + b.width / 2, y: b.top - box.top + base - g.actualBoundingBoxAscent };
      });
    }
    $$('.cp-grid').forEach(function (g) {
      var ts = $$('.cp-tile', g), n = ts.length, top = Math.min(3, n), W = 520, gap = 40, H = 325 + 0;
      ts.forEach(function (t, k) {
        var row = k < top ? 0 : 1, cnt = row ? n - top : top, idx = row ? k - top : k, x0 = (1920 - (cnt * W + (cnt - 1) * gap)) / 2;
        t.style.left = (x0 + idx * (W + gap)) + 'px'; t.style.top = (200 + row * (H + 40)) + 'px';
      });
    });
    var starts = {};
    SC.forEach(function (s) { starts[String(s.i)] = s.start + (s.type === 'hero' ? .8 : .4); if (s.type === 'steps') for (var k = 0; k < s.n; k++) starts[s.i + '.' + k] = s.start + .4 + k * s.per - .35; if (s.type === 'stats') for (var j = 0; j < 4; j++) starts[s.i + '.' + j] = s.start + .7 + j * .3; });
    document.getAnimations().forEach(function (an) {
      an.pause();
      var tg = an.effect && an.effect.target, host = tg && tg.closest && tg.closest('[data-s]');
      var timing = an.effect.getComputedTiming(), hold = null, nm = an.animationName;
      if (HOLD[nm] != null) hold = (timing.delay || 0) / 1000 + HOLD[nm] * timing.duration / 1000;
      anims.push({ an: an, start: host ? (starts[host.getAttribute('data-s')] || 0) : 0, hold: hold });
    });
    window.seek(0);
    return anims.length;
  })();
})();
