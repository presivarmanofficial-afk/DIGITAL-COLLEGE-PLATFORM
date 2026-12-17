/* Core UI Interactions — Sidebar, Password Visibility, Loading States */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    if (window.lucide && typeof window.lucide.createIcons === "function") {
      window.lucide.createIcons();
    }

    initSidebarDrawer();
    initPasswordToggles();
    initFormLoadingStates();
  });

  function initSidebarDrawer() {
    var openBtn = document.querySelector("[data-sidebar-open]");
    var sidebar = document.querySelector("[data-sidebar]");
    var backdrop = document.querySelector("[data-sidebar-backdrop]");
    if (!openBtn || !sidebar || !backdrop) return;

    function toggle(open) {
      sidebar.classList.toggle("is-open", open);
      backdrop.classList.toggle("is-open", open);
      openBtn.setAttribute("aria-expanded", String(open));
    }

    openBtn.addEventListener("click", function () {
      toggle(!sidebar.classList.contains("is-open"));
    });
    backdrop.addEventListener("click", function () {
      toggle(false);
    });
  }

  function initPasswordToggles() {
    var toggles = document.querySelectorAll("[data-toggle-password]");
    toggles.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var targetId = btn.getAttribute("data-toggle-password");
        var input = document.getElementById(targetId);
        if (!input) return;
        var nextType = input.type === "password" ? "text" : "password";
        input.type = nextType;
        btn.setAttribute("aria-label", nextType === "text" ? "Hide password" : "Show password");
        btn.setAttribute("aria-pressed", String(nextType === "text"));
      });
    });
  }

  function initFormLoadingStates() {
    var forms = document.querySelectorAll("form[data-loading-form]");
    forms.forEach(function (form) {
      form.addEventListener("submit", function () {
        if (typeof form.checkValidity === "function" && !form.checkValidity()) {
          return;
        }
        var submitBtn = form.querySelector('button[type="submit"]');
        if (!submitBtn || submitBtn.classList.contains("is-loading")) return;
        submitBtn.classList.add("is-loading");
        var label = submitBtn.getAttribute("data-loading-text") || "Processing...";
        submitBtn.innerHTML = '<span class="spinner" aria-hidden="true"></span> ' + label;
      });
    });
  }
})();
