/* Auth Form Client Validation Helpers */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var confirmInput = document.getElementById("confirm_password");
    var passwordInput = document.getElementById("password");
    if (!confirmInput || !passwordInput) return;

    function syncMatchValidity() {
      if (confirmInput.value && confirmInput.value !== passwordInput.value) {
        confirmInput.setCustomValidity("Passwords must match.");
      } else {
        confirmInput.setCustomValidity("");
      }
    }

    passwordInput.addEventListener("input", syncMatchValidity);
    confirmInput.addEventListener("input", syncMatchValidity);
  });
})();
