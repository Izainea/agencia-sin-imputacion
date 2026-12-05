/* Versión de veinte minutos: avance por pasos, teclado, desplazamiento y enlaces por hash. */
(function () {
  'use strict';
  var raiz = document.documentElement;
  var escenas = Array.prototype.slice.call(document.querySelectorAll('.escena'));
  var N = escenas.length;
  if (!N) return;

  var quieto = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var conPasos = !quieto;
  if (!conPasos) raiz.classList.remove('pasos');

  var voz = document.getElementById('voz');
  var elCuenta = document.querySelector('.avance .cuenta');
  var elPuntos = document.querySelector('.avance .puntos');
  var elHilo = document.querySelector('.hilo3');

  function lista(nodos) { return Array.prototype.slice.call(nodos); }
  function palabras(texto) {
    var t = texto.replace(/[\n\t]/g, ' ').trim();
    return t ? t.split(/ +/).length : 0;
  }

  var datos = escenas.map(function (s) {
    var max = 0;
    var els = lista(s.querySelectorAll('[data-paso]')).map(function (el) {
      var a = parseInt(el.getAttribute('data-paso'), 10);
      var b = el.hasAttribute('data-hasta') ? parseInt(el.getAttribute('data-hasta'), 10) : 99;
      if (a > max) max = a;
      return { el: el, a: a, b: b, hoja: !el.querySelector('[data-paso]'), espera: parseInt(el.getAttribute('data-espera') || '0', 10) };
    });
    return { s: s, els: els, max: conPasos ? max : 0, p: 0, abre: parseInt(s.getAttribute('data-abre') || '1', 10) };
  });

  var act = 0;          // escena actual
  var auto = false;     // sin reproducción sola: se avanza con teclado o clic
  var reloj = null;
  var bloqueo = 0;      // mientras dura un desplazamiento pedido por teclado

  /* Números que cuentan */
  function conPuntos(n) {
    var s = String(n), r = '';
    while (s.length > 3) { r = '.' + s.slice(-3) + r; s = s.slice(0, -3); }
    return s + r;
  }
  function contar(el, retraso) {
    var fin = parseInt(el.getAttribute('data-cuenta'), 10);
    var dur = parseInt(el.getAttribute('data-dur') || '1500', 10);
    if (el._c) { cancelAnimationFrame(el._c); clearTimeout(el._t); }
    el.textContent = '0';
    el._t = setTimeout(function () {
      var t0 = performance.now();
      (function cuadro(ahora) {
        var k = Math.min(1, (ahora - t0) / dur);
        var suave = dur > 3000 ? k : 1 - Math.pow(1 - k, 3);
        el.textContent = conPuntos(Math.round(fin * suave));
        if (k < 1) el._c = requestAnimationFrame(cuadro);
      })(t0);
    }, retraso);
  }
  function cuentas(el) {
    var objetivos = el.hasAttribute('data-cuenta') ? [el] : lista(el.querySelectorAll('[data-cuenta]'));
    if (!objetivos.length) return;
    var i = parseFloat(getComputedStyle(el).getPropertyValue('--i')) || 0;
    objetivos.forEach(function (o) { contar(o, i * 280 + 150); });
  }

  /* Estado de una escena */
  function pon(i, p, callado) {
    var d = datos[i];
    p = Math.max(0, Math.min(d.max, p));
    d.p = p;
    d.s.setAttribute('data-p', p);
    d.s.classList.toggle('abre', p < d.abre);
    var nuevos = [];
    d.els.forEach(function (x) {
      var on = x.a <= p && p <= x.b;
      var estaba = x.el.classList.contains('on');
      x.el.classList.toggle('on', on);
      x.el.classList.toggle('antes', on && p > x.a);
      x.el.classList.toggle('ido', p > x.b);
      if (on && !estaba) {
        if (!callado) cuentas(x.el);
        if (x.hoja && x.a === p) nuevos.push(x.el);
      }
    });
    if (i === act && !callado) {
      pinta();
      if (voz) {
        var texto = nuevos.map(function (e) {
          return e.namespaceURI === 'http://www.w3.org/2000/svg' && e.tagName !== 'text' && e.tagName !== 'g' ? '' : e.textContent.trim();
        }).filter(Boolean).join(' ');
        voz.textContent = 'Escena ' + (i + 1) + ' de ' + N + (d.max ? ', paso ' + p + ' de ' + d.max : '') + '. ' +
          (p === 0 ? d.s.querySelector('.pregunta').textContent : texto);
      }
    }
  }

  function espera(i) {
    var d = datos[i], p = d.p;
    if (p < d.abre && p === 0) return 1900;
    var n = 0, fija = 0;
    d.els.forEach(function (x) {
      if (x.a !== p) return;
      if (x.hoja) n += palabras(x.el.textContent);
      if (x.espera > fija) fija = x.espera;
    });
    return Math.max(fija, Math.min(6500, 1700 + n * 180));
  }

  function programa() {
    clearTimeout(reloj);
    if (!auto || !conPasos) return;
    var i = act, d = datos[i];
    if (d.p >= d.max) return;
    reloj = setTimeout(function () {
      if (!auto || act !== i) return;
      pon(i, d.p + 1);
      escribeHash();
      programa();
    }, espera(i));
  }

  /* Barra: escena n de N, puntos de paso y línea de tres nodos */
  function pinta() {
    var d = datos[act];
    document.body.setAttribute('data-tono', d.s.classList.contains('oscura') ? 'oscuro' : 'claro');
    if (elCuenta) elCuenta.textContent = (act + 1) + ' / ' + N;
    if (elPuntos) {
      if (elPuntos.children.length !== d.max + 1) {
        elPuntos.innerHTML = '';
        for (var k = 0; k <= d.max; k++) elPuntos.appendChild(document.createElement('span'));
      }
      lista(elPuntos.children).forEach(function (pt, k) { pt.classList.toggle('si', k <= d.p); });
    }
    if (elHilo) {
      var f = (act + (d.max ? d.p / d.max : 1)) / N;
      elHilo.style.setProperty('--av', (f * 100).toFixed(1) + '%');
      lista(elHilo.children).forEach(function (n, k) { n.classList.toggle('si', f >= k / 2 - 0.001); });
    }
  }

  function escribeHash() {
    var d = datos[act];
    var h = '#' + d.s.id + (!auto && d.p > 0 ? '-' + d.p : '');
    try { if (location.hash !== h) history.replaceState(null, '', h); } catch (e) { /* sin historial */ }
  }

  function alinea(i, deGolpe) {
    bloqueo = Date.now() + 1100;
    datos[i].s.scrollIntoView({ behavior: deGolpe || quieto ? 'auto' : 'smooth', block: 'start' });
  }

  function ir(i, p, deGolpe) {
    i = Math.max(0, Math.min(N - 1, i));
    act = i;
    pon(i, p);
    pinta();
    alinea(i, deGolpe);
    escribeHash();
  }

  function manual() { auto = false; clearTimeout(reloj); }

  function siguiente() {
    manual();
    var d = datos[act];
    if (d.p < d.max) {
      pon(act, d.p + 1);
      if (Math.abs(d.s.getBoundingClientRect().top) > 6) alinea(act);
      escribeHash();
    } else if (act < N - 1) ir(act + 1, 0);
  }
  function anterior() {
    manual();
    var d = datos[act];
    if (d.p > 0) {
      pon(act, d.p - 1);
      if (Math.abs(d.s.getBoundingClientRect().top) > 6) alinea(act);
      escribeHash();
    } else if (act > 0) ir(act - 1, datos[act - 1].max);
  }

  /* Teclado */
  document.addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    var enControl = e.target && e.target.closest && e.target.closest('a, button, input, textarea, select');
    switch (e.key) {
      case ' ': case 'Spacebar':
        if (enControl) return;
        if (e.shiftKey) anterior(); else siguiente();
        break;
      case 'ArrowRight': case 'ArrowDown': case 'PageDown': siguiente(); break;
      case 'ArrowLeft': case 'ArrowUp': case 'PageUp': anterior(); break;
      case 'Home': manual(); ir(0, 0); break;
      case 'End': manual(); ir(N - 1, 0); break;
      default: return;
    }
    e.preventDefault();
  });

  /* Clic en la pantalla */
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button) return;
    if (e.target.closest && e.target.closest('a, button, .barra, .pie')) return;
    var sel = window.getSelection && String(window.getSelection());
    if (sel) return;
    siguiente();
  });

  /* Desplazamiento con rueda o táctil: vuelve la reproducción sola */
  function libre() { /* la reproducción sola está desactivada */ }
  window.addEventListener('wheel', libre, { passive: true });
  window.addEventListener('touchmove', libre, { passive: true });

  function mira() {
    var y = window.innerHeight * 0.45, mejor = 0;
    for (var i = 0; i < N; i++) {
      if (escenas[i].getBoundingClientRect().top <= y) mejor = i;
    }
    return mejor;
  }
  var pendiente = false;
  window.addEventListener('scroll', function () {
    if (pendiente) return;
    pendiente = true;
    requestAnimationFrame(function () {
      pendiente = false;
      if (Date.now() < bloqueo) return;
      var i = mira();
      if (i !== act) {
        act = i;
        pinta();
        if (auto) { escribeHash(); programa(); }
      }
    });
  }, { passive: true });

  /* Hash: #escena o #escena-paso */
  function leeHash() {
    var h = decodeURIComponent(location.hash.replace('#', ''));
    if (!h) return null;
    for (var i = 0; i < N; i++) if (escenas[i].id === h) return { i: i, p: null };
    var m = /^(.+)-([0-9]+)$/.exec(h);
    if (m) for (var j = 0; j < N; j++) if (escenas[j].id === m[1]) return { i: j, p: parseInt(m[2], 10) };
    return null;
  }
  window.addEventListener('hashchange', function () {
    var r = leeHash();
    if (!r) return;
    if (r.p !== null) manual();
    ir(r.i, r.p === null ? (auto ? datos[r.i].p : 0) : r.p, true);
    programa();
  });

  /* Arranque */
  datos.forEach(function (d, i) { pon(i, 0, true); });
  var inicio = leeHash();
  if (inicio) {
    if (inicio.p !== null) manual();
    act = inicio.i;
    pon(act, inicio.p || 0);
    pinta();
    alinea(act, true);
  } else {
    act = mira();
    pinta();
  }
  window.addEventListener('load', function () {
    if (inicio) alinea(act, true);
    programa();
  });
})();
