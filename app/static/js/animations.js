/* GSAP Entrance & Stat Counter Motion (respects prefers-reduced-motion) */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reducedMotion || !window.gsap) {
      return;
    }

    var cards = document.querySelectorAll("[data-stagger-card]");
    if (cards.length > 0) {
      window.gsap.from(cards, {
        y: 14,
        opacity: 0,
        duration: 0.45,
        stagger: 0.06,
        ease: "power2.out",
        clearProps: "transform,opacity"
      });
    }

    var counters = document.querySelectorAll("[data-count-up]");
    counters.forEach(function (el) {
      var target = Number(el.getAttribute("data-count-up"));
      if (!Number.isFinite(target) || target <= 0) return;
      var state = { val: 0 };
      window.gsap.to(state, {
        val: target,
        duration: 0.65,
        ease: "power1.out",
        onUpdate: function () {
          el.textContent = String(Math.round(state.val));
        }
      });
    });
  });
})();
