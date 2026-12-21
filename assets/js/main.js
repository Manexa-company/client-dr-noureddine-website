/* Tiny script: map lazy-load, floating WhatsApp button, year. No trackers. */
(function () {
  "use strict";

  // 1. Google Maps iframe loads ONLY when the visitor taps the button.
  document.querySelectorAll("[data-map-embed]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var canvas = btn.closest(".map__canvas");
      var frame = document.createElement("iframe");
      frame.src = btn.getAttribute("data-map-embed");
      frame.title = btn.getAttribute("data-map-title") || "Map";
      frame.loading = "lazy";
      frame.referrerPolicy = "no-referrer-when-downgrade";
      frame.setAttribute("allowfullscreen", "");
      canvas.innerHTML = "";
      canvas.appendChild(frame);
    });
  });

  // 2. Floating WhatsApp button: always visible on mobile; on large screens,
  //    hidden while the hero WhatsApp button is already on screen.
  var fab = document.querySelector(".fab");
  var heroCta = document.querySelector("[data-hero-cta]");
  if (fab && heroCta && "IntersectionObserver" in window && window.matchMedia) {
    var wide = window.matchMedia("(min-width: 1024px)");
    var heroVisible = true;
    var update = function () { fab.classList.toggle("is-hidden", wide.matches && heroVisible); };
    new IntersectionObserver(function (entries) {
      heroVisible = entries[0].isIntersecting;
      update();
    }).observe(heroCta);
    if (wide.addEventListener) wide.addEventListener("change", update);
    update();
  }

  // 3. Keep the © year current.
  var y = document.querySelector("[data-year]");
  if (y) y.textContent = new Date().getFullYear();
})();
