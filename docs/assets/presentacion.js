/* Navegación de la presentación: teclado, progreso, índice, revelado e impresión. Sin dependencias. */
(function () {
  "use strict";

  var slides = Array.prototype.slice.call(document.querySelectorAll(".slide"));
  if (!slides.length) return;

  var total = slides.length;
  var contN = document.getElementById("cont-n");
  var barra = document.getElementById("progreso-barra");
  var progreso = document.getElementById("progreso");
  var indice = document.getElementById("indice");
  var enlacesBloque = Array.prototype.slice.call(document.querySelectorAll(".bloques a"));
  var enlacesIndice = Array.prototype.slice.call(document.querySelectorAll(".indice .panel a"));
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  var actual = -1;
  var listo = false;

  /* Revelado al entrar en cada sección */
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("vista"); io.unobserve(e.target); }
      });
    }, { threshold: 0.12 });
    slides.forEach(function (s) { io.observe(s); });
  } else {
    slides.forEach(function (s) { s.classList.add("vista"); });
  }

  /* Sección actual, contador, progreso y hash */
  function indiceActual() {
    var linea = window.innerHeight * 0.4;
    var idx = 0;
    for (var i = 0; i < total; i++) {
      if (slides[i].getBoundingClientRect().top <= linea) idx = i;
    }
    return idx;
  }

  function actualizar() {
    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    var frac = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
    barra.style.width = (frac * 100).toFixed(2) + "%";

    var idx = indiceActual();
    if (idx === actual) return;
    actual = idx;
    var s = slides[idx];
    contN.textContent = String(idx + 1);
    progreso.setAttribute("aria-valuenow", String(idx + 1));
    progreso.setAttribute("aria-valuetext", "Sección " + (idx + 1) + " de " + total);

    var bloque = s.getAttribute("data-bloque");
    enlacesBloque.forEach(function (a) {
      if (a.getAttribute("data-bloque") === bloque) {
        a.setAttribute("aria-current", "true");
        /* En pantallas estrechas la fila de bloques se desplaza sola hasta el bloque activo */
        var nav = a.parentNode;
        if (nav.scrollWidth > nav.clientWidth) {
          nav.scrollLeft = a.offsetLeft - nav.offsetLeft - (nav.clientWidth - a.offsetWidth) / 2;
        }
      } else a.removeAttribute("aria-current");
    });
    enlacesIndice.forEach(function (a) {
      if (a.getAttribute("href") === "#" + s.id) a.setAttribute("aria-current", "true");
      else a.removeAttribute("aria-current");
    });

    if (listo && (idx > 0 || window.location.hash)) {
      try { history.replaceState(null, "", "#" + s.id); } catch (err) { /* sin historial en este contexto */ }
    }
  }

  var pendiente = false;
  function alDesplazar() {
    if (pendiente) return;
    pendiente = true;
    window.requestAnimationFrame(function () { pendiente = false; actualizar(); });
  }
  window.addEventListener("scroll", alDesplazar, { passive: true });
  window.addEventListener("resize", alDesplazar);
  actualizar();
  window.setTimeout(function () { listo = true; document.documentElement.classList.add("suave"); actualizar(); }, 400);

  /* Ir a una sección */
  function ir(i) {
    i = Math.max(0, Math.min(total - 1, i));
    slides[i].scrollIntoView({ behavior: reduce.matches ? "auto" : "smooth", block: "start" });
  }

  /* Teclado: flechas, espacio, AvPág, RePág, Inicio y Fin */
  document.addEventListener("keydown", function (e) {
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target;
    var etiqueta = t && t.tagName ? t.tagName.toLowerCase() : "";
    if (etiqueta === "input" || etiqueta === "textarea" || etiqueta === "select" || (t && t.isContentEditable)) return;

    if (e.key === "Escape" && indice.open) { indice.open = false; indice.querySelector("summary").focus(); return; }

    var esEspacio = e.key === " " || e.key === "Spacebar";
    if (esEspacio && (etiqueta === "summary" || etiqueta === "button" || etiqueta === "a")) return;
    if (indice.open) return;

    var enTabla = t && t.closest && t.closest(".tabla-wrap");
    var s = slides[indiceActual()];
    var r = s.getBoundingClientRect();
    var margen = 12;
    var quedaAbajo = r.bottom > window.innerHeight + margen;
    var quedaArriba = r.top < -margen;
    var idx = slides.indexOf(s);

    switch (e.key) {
      case "ArrowRight":
        if (enTabla) return;
        e.preventDefault(); ir(idx + 1); break;
      case "ArrowLeft":
        if (enTabla) return;
        e.preventDefault(); ir(quedaArriba ? idx : idx - 1); break;
      case "ArrowDown":
      case "PageDown":
        if (quedaAbajo) return;
        e.preventDefault(); ir(idx + 1); break;
      case "ArrowUp":
      case "PageUp":
        if (quedaArriba) return;
        e.preventDefault(); ir(idx - 1); break;
      case " ":
      case "Spacebar":
        if (e.shiftKey) { if (quedaArriba) return; e.preventDefault(); ir(idx - 1); }
        else { if (quedaAbajo) return; e.preventDefault(); ir(idx + 1); }
        break;
      case "Home":
        e.preventDefault(); ir(0); break;
      case "End":
        e.preventDefault(); ir(total - 1); break;
      default:
    }
  });

  /* Índice: se cierra al elegir una sección o al pulsar fuera */
  indice.addEventListener("click", function (e) {
    if (e.target.closest && e.target.closest(".panel a")) indice.open = false;
  });
  document.addEventListener("click", function (e) {
    if (indice.open && !indice.contains(e.target)) indice.open = false;
  });

  /* Impresión: todo visible y las ampliaciones abiertas */
  var abiertas = [];
  window.addEventListener("beforeprint", function () {
    slides.forEach(function (s) { s.classList.add("vista"); });
    abiertas = [];
    Array.prototype.forEach.call(document.querySelectorAll("details.amp"), function (d) {
      abiertas.push(d.open); d.open = true;
    });
  });
  window.addEventListener("afterprint", function () {
    Array.prototype.forEach.call(document.querySelectorAll("details.amp"), function (d, i) {
      d.open = !!abiertas[i];
    });
  });
})();
