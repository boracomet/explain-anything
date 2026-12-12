/* Deterministic timeline for the Go Anything intro video. window.seek(t) renders the frame at t seconds. */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var cl = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };
  var p = function (t, a, b) { return cl((t - a) / (b - a)); };
  var eo = function (x) { return 1 - Math.pow(1 - x, 3); };
  var eio = function (x) { return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
  var bo = function (x) { var c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  var lerp = function (a, b, k) { return a + (b - a) * k; };
  var S = window.S, ST0 = window.STEP0, SL = window.STEPLEN;
  var stage = $('#stage');

  // local start time for the site's own CSS animations, per art block
  var ART = { hero: 6.8, pr: 37.7, lv: 38.0, ag: 45.9, gt: 51.6 };
  for (var i = 0; i < 5; i++) ART['st' + i] = ST0 + i * SL - 0.35;
  var HOLD = { ivFade: .68, ivDrop: .8, gRise: .78 };   // freeze one-shot reveals once shown
  var anims = [];

  function rise(el, k, dy) { // k: 0..1 entrance
    var e = eo(k);
    el.style.opacity = e; el.style.transform = 'translateY(' + ((1 - e) * (dy || 40)) + 'px)';
  }
  function show(el, on) { el.style.visibility = on ? 'visible' : 'hidden'; }

  // ---------- measurements (after fonts) ----------
  var logo = $('#logo'), LW, LH, logoChs = $$('#logo .ch'), logoImg = $('#logo img');
  var wmChars = [], runner = $('#runner');
  function measure() {
    LW = logo.offsetWidth; LH = logo.offsetHeight;
    var wm = $('#wm'), box = stage.getBoundingClientRect(), st = getComputedStyle(wm);
    var c = document.createElement('canvas').getContext('2d');
    c.font = st.fontWeight + ' ' + st.fontSize + ' ' + st.fontFamily;
    var m = c.measureText('Mg');
    wmChars = $$('span', wm).filter(function (s) { return s.textContent.trim(); }).map(function (s) {
      var b = s.getBoundingClientRect(), g = c.measureText(s.textContent);
      var base = (b.height - m.fontBoundingBoxAscent - m.fontBoundingBoxDescent) / 2 + m.fontBoundingBoxAscent;
      return { x: b.left - box.left + b.width / 2, y: b.top - box.top + base - g.actualBoundingBoxAscent, w: b.width };
    });
  }

  var typed = 'Introduction';
  var TTY = [
    [46.5, 47.9, '$ go install github.com/boracomet/go-anything/cmd/go-anything@latest', 'cmd'],
    [48.2, 48.7, '$ go-anything setup', 'cmd'],
    [49.0, 49.0, '✓ MCP server and skill registered', 'ok'],
    [49.4, 49.4, '✓ Claude Code · Codex · Cursor · Gemini CLI · OpenCode', 'ok'],
  ];
  var SEC = [[6, 'Introduction'], [13.3, 'Languages'], [19.2, 'How it works'], [37.2, 'Real-world ports'], [45.6, 'Install'], [51.5, 'Get started']];

  function inS(t, k) { return t >= S[k][0] && t <= S[k][1]; }

  window.seek = function (t) {
    // ---- site animations, scene-local
    anims.forEach(function (a) {
      var lt = Math.max(0, t - a.start);
      if (a.hold != null) lt = Math.min(lt, a.hold);
      a.an.currentTime = lt * 1000;
    });

    // ---- layer visibility
    Object.keys(S).forEach(function (k) { show($('#' + k), inS(t, k)); });

    // ================= INTRO =================
    if (inS(t, 'intro')) {
      $$('#intro .hair').forEach(function (h, i) {
        var k = eio(p(t, .1 + i * .12, 1.1 + i * .12)), out = 1 - p(t, 5.5, 6.1);
        h.style.transform = (h.classList.contains('h') ? 'scaleX(' : 'scaleY(') + k + ')'; h.style.opacity = out;
      });
      var n = Math.round(p(t, .45, 1.35) * typed.length);
      $('#typed').textContent = typed.slice(0, n);
      var tag = $('#intro .tag'); tag.style.opacity = 1 - p(t, 5.4, 5.9);
      $('#intro .cur').style.opacity = (t > 1.35 && Math.floor(t * 2.6) % 2) ? 0 : 1;
      var sub = $('#intro .sub'); rise(sub, p(t, 2.9, 3.6), 30); sub.style.opacity = eo(p(t, 2.9, 3.6)) * (1 - p(t, 5.4, 5.9));
    }

    // ================= LOGO (intro -> header) =================
    var lk = eio(p(t, 5.75, 6.75));
    var x0 = (1920 - LW) / 2, y0 = 400, sc1 = 40 / 200;
    var lx = lerp(x0, 56, lk), ly = lerp(y0, 20, lk), ls = lerp(1, sc1, lk);
    logo.style.transform = 'translate(' + lx + 'px,' + ly + 'px) scale(' + ls + ')';
    logo.style.opacity = 1 - p(t, 55.3, 55.7);
    var ik = p(t, .95, 1.5);
    logoImg.style.transform = 'translateY(' + ((1 - bo(ik)) * -160) + 'px) rotate(' + ((1 - eo(ik)) * -18) + 'deg)';
    logoImg.style.opacity = eo(p(t, .95, 1.15));
    logoChs.forEach(function (c, i) {
      var k = p(t, 1.45 + i * .065, 1.95 + i * .065);
      c.style.opacity = eo(k); c.style.transform = 'translateY(' + ((1 - bo(k)) * 0.55) + 'em)';
    });

    // ================= HEADER =================
    var hdr = $('#hdr'), hk = eo(p(t, 6.0, 6.7)), hout = eio(p(t, 55.2, 55.8));
    show(hdr, t >= 6 && t < 55.9);
    hdr.style.transform = 'translateY(' + ((1 - hk) * -84 - hout * 84) + 'px)';
    var label = ''; SEC.forEach(function (s) { if (t >= s[0]) label = s[1]; });
    $('#sec').textContent = label;
    $('#sec').style.opacity = 1;
    $('#bar').style.width = (p(t, 6, 55.4) * 1920) + 'px';

    // ================= HERO =================
    if (inS(t, 'hero')) {
      rise($('#hero .eyebrow'), p(t, 6.6, 7.1), 20);
      $$('#hero h1 .w').forEach(function (w, i) { rise(w, p(t, 6.8 + i * .085, 7.35 + i * .085), 70); });
      rise($('#hero .lead'), p(t, 8.1, 8.8), 30);
      var pk = eio(p(t, 6.3, 7.2));
      var pan = $('#hero .panel'); pan.style.clipPath = 'inset(0 0 0 ' + ((1 - pk) * 100) + '%)';
      $('#hero .artwrap').style.transform = 'scale(' + (1 + p(t, 6.5, 13.6) * .07) + ')';
    }

    // ================= LANGUAGES =================
    if (inS(t, 'langs')) {
      var L = $('#langs'), gk = eio(p(t, 13.0, 13.65));
      L.style.clipPath = 'inset(84px 0 0 ' + ((1 - gk) * 920) + 'px)';
      rise($('#langs .eyebrow'), p(t, 13.5, 13.9), 20);
      rise($('#langs h2'), p(t, 13.6, 14.1), 40);
      var fly = eio(p(t, 17.3, 18.1));
      $$('#langs .chip').forEach(function (c, i) {
        var k = p(t, 14.0 + i * .11, 14.45 + i * .11), e = bo(k);
        var r = c.getBoundingClientRect ? null : null;
        var cx = c.offsetLeft + c.offsetWidth / 2 + 120, cy = c.offsetTop + c.offsetHeight / 2 + 360;
        var dx = (960 - cx) * fly, dy = (556 - cy) * fly;
        c.style.opacity = cl(k * 2) * (1 - p(t, 17.75, 18.1));
        c.style.transform = 'translate(' + dx + 'px,' + dy + 'px) scale(' + ((.7 + .3 * e) * (1 - .75 * fly)) + ')';
        var b = c.querySelector('[data-count]');
        if (b) { var N = +b.getAttribute('data-count'), v = Math.round(N * eo(p(t, 14.3 + i * .11, 15.5 + i * .11))); b.textContent = v.toLocaleString('en-US') + '/' + N.toLocaleString('en-US'); }
      });
      var hd = 1 - p(t, 17.2, 17.6);
      $('#langs h2').style.opacity = eo(p(t, 13.6, 14.1)) * hd; $('#langs .eyebrow').style.opacity = eo(p(t, 13.5, 13.9)) * hd;
      var cube = $('#gocube'), ck = p(t, 17.75, 18.3);
      cube.style.top = '556px';
      cube.style.opacity = ck > 0 ? 1 : 0;
      cube.style.transform = 'scale(' + (bo(ck) * (1 + .08 * Math.sin(Math.max(0, t - 18.3) * 6) * (1 - p(t, 18.3, 19)))) + ') rotate(' + ((1 - eo(ck)) * -45) + 'deg)';
      var ring = $('#gocube .ring'), rk = p(t, 18.2, 18.9);
      ring.style.transform = 'scale(' + (1 + rk * .8) + ')'; ring.style.opacity = rk > 0 ? 1 - rk : 0;
    }

    // ================= STEPS =================
    if (inS(t, 'steps')) {
      var SP = $('#steps'), rk2 = eio(p(t, 18.75, 19.55));
      SP.style.clipPath = 'circle(' + (rk2 * 2300) + 'px at 960px 556px)';
      var panels = $$('#steps .st-panel'), texts = $$('#steps .st-text'), bars = $$('#steps .prog i');
      panels.forEach(function (pn, i) {
        var ts = ST0 + i * SL;
        var k = i === 0 ? 1 : eio(p(t, ts - .15, ts + .45));
        pn.style.transform = 'translateY(' + ((1 - k) * 100) + '%)';
        pn.querySelector('.artwrap').style.transform = 'scale(' + (1 + .06 * p(t, ts - .2, ts + SL + .5)) + ')';
      });
      texts.forEach(function (tx, i) {
        var ts = ST0 + i * SL, te = ts + SL;
        var vis = t >= ts - .05 && t <= te + .05;
        tx.style.visibility = vis ? 'visible' : 'hidden';
        var out = i < 4 ? eio(p(t, te - .35, te)) : eio(p(t, 36.9, 37.3));
        Array.prototype.forEach.call(tx.children, function (ch, j) {
          var k = eo(p(t, ts + .05 + j * .08, ts + .55 + j * .08));
          ch.style.opacity = k * (1 - out);
          ch.style.transform = 'translateY(' + ((1 - k) * 50 - out * 40) + 'px)';
        });
        bars[i].style.width = (p(t, ts, te) * 100) + '%';
      });
      $('#steps .prog').style.opacity = 1 - p(t, 36.9, 37.3);
    }

    // ================= PROOF =================
    if (inS(t, 'proof')) {
      var PR = $('#proof'), wk = eio(p(t, 37.0, 37.6));
      PR.style.clipPath = 'inset(' + ((1 - wk) * 100) + '% 0 0 0)';
      rise($('#proof .head'), p(t, 37.4, 37.9), 30);
      [['#pc1', 37.6], ['#pc2', 37.9]].forEach(function (c) {
        var k = eo(p(t, c[1], c[1] + .7)); var el = $(c[0]);
        el.style.opacity = k; el.style.transform = 'translateY(' + ((1 - k) * 160) + 'px)';
      });
      $('#cnt1').textContent = (1 + 12.8 * eo(p(t, 38.6, 40.6))).toFixed(1);
      $('#cnt2').textContent = Math.round(100 * (1 - eo(p(t, 39.2, 41.2))));
      $$('#proof .art-a .artwrap').forEach(function (a) { a.style.transform = 'scale(' + (1 + .06 * p(t, 37.6, 45.8)) + ')'; });
    }

    // ================= AGENTS =================
    if (inS(t, 'agents')) {
      var AG = $('#agents'), ak = eio(p(t, 45.4, 46.0));
      AG.style.clipPath = 'inset(0 0 0 ' + ((1 - ak) * 100) + '%)';
      rise($('#agents .eyebrow'), p(t, 45.9, 46.3), 20);
      rise($('#agents h2'), p(t, 46.0, 46.6), 50);
      rise($('#agents .term'), p(t, 46.2, 46.8), 40);
      var html = '';
      TTY.forEach(function (l) {
        if (t < l[0]) return;
        var n = l[1] > l[0] ? Math.round(p(t, l[0], l[1]) * l[2].length) : l[2].length;
        var s = l[2].slice(0, n).replace(/&/g, '&amp;').replace(/</g, '&lt;');
        if (l[3] === 'cmd') s = s.replace(/^\$/, '<span class="p">$</span>');
        else s = '<span class="ok">' + s + '</span>';
        html += s + '\n';
      });
      var cur = (Math.floor(t * 2.6) % 2) ? '' : '▍';
      $('#tty').innerHTML = html.replace(/\n$/, '') + (t > 49.4 ? '\n<span class="p">$</span> ' + cur : cur);
      $('#agents .artwrap').style.transform = 'scale(' + (1 + .05 * p(t, 45.6, 51.6)) + ')';
    }

    // ================= GATE =================
    if (inS(t, 'gate')) {
      var GT = $('#gate'), gk2 = eio(p(t, 51.2, 51.8));
      GT.style.clipPath = 'inset(0 ' + ((1 - gk2) * 100) + '% 0 0)';
      rise($('#gate .eyebrow'), p(t, 51.6, 52.0), 20);
      $$('#gate .w').forEach(function (w, i) { rise(w, p(t, 51.8 + i * .12, 52.35 + i * .12), 70); });
      rise($('#gate .by'), p(t, 52.9, 53.4), 20);
      $('#gate .artwrap').style.transform = 'scale(' + (1 + .05 * p(t, 51.4, 55.8)) + ')';
    }

    // ================= OUTRO =================
    if (inS(t, 'outro')) {
      var OU = $('#outro'); OU.style.opacity = eo(p(t, 55.4, 55.8));
      OU.style.background = '#fdfdfc';
      $$('#wm span').forEach(function (s, i) {
        var k = p(t, 55.7 + i * .05, 56.3 + i * .05);
        s.style.opacity = eo(k); s.style.transform = 'translateY(' + ((1 - bo(k)) * 220) + 'px)';
      });
      rise($('#outro .meta'), p(t, 56.7, 57.3), 30);
      // gopher hops over the letters, left to right
      var A = 56.9, B = 59.3, n = wmChars.length;
      var frame = Math.floor(t * 12) % 8;
      runner.style.backgroundPosition = (-frame * 72) + 'px 0';
      var W = 72, H = 84, x, y, sq = 1;
      if (t < A) { x = wmChars[0].x - 140; y = wmChars[0].y; runner.style.opacity = p(t, 56.5, A); }
      else {
        runner.style.opacity = 1;
        var u = p(t, A, B) * (n - 1), j = Math.min(n - 2, Math.floor(u)), q = u - j;
        var a = wmChars[j], b = wmChars[j + 1];
        var lift = Math.max(70, Math.abs(b.y - a.y) * .6 + 50);
        x = lerp(a.x, b.x, q); y = lerp(a.y, b.y, q) - 4 * lift * q * (1 - q);
        if (t >= B) { x = wmChars[n - 1].x; y = wmChars[n - 1].y; frame = 0; runner.style.backgroundPosition = '0 0'; }
        sq = (q < .08 || q > .92) && t < B ? .86 : 1;
      }
      runner.style.transform = 'translate(' + (x - W / 2) + 'px,' + (y - H + 6) + 'px) scale(' + (-(2 - sq)) + ',' + sq + ')';
      var fin = p(t, 59.55, 60);
      $('#flash').style.opacity = 0;
      OU.style.filter = '';
      stage.style.opacity = 1;
    }
  };

  window.ready = (async function () {
    await document.fonts.ready;
    await Promise.all($$('img').map(function (im) { return im.decode().catch(function () {}); }));
    measure();
    document.getAnimations().forEach(function (an) {
      an.pause();
      var tg = an.effect && an.effect.target, host = tg && tg.closest && tg.closest('[data-s]');
      var start = host ? ART[host.getAttribute('data-s')] : 0;
      var timing = an.effect.getComputedTiming(), hold = null, nm = an.animationName;
      if (HOLD[nm] != null) hold = (timing.delay || 0) / 1000 + HOLD[nm] * timing.duration / 1000;
      anims.push({ an: an, start: start || 0, hold: hold });
    });
    window.seek(0);
    return anims.length;
  })();
})();
