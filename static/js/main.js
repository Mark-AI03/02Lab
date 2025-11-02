document.addEventListener("DOMContentLoaded", () => {
  const forms = document.querySelectorAll(".js-validate");

  forms.forEach((form) => {
    const submitButton = form.querySelector("[data-loading-text]");
    const buttonLabel = submitButton
      ? submitButton.querySelector(".button__label")
      : null;
    const originalButtonText = buttonLabel
      ? buttonLabel.textContent
      : submitButton
      ? submitButton.textContent
      : null;

    const clearErrors = () => {
      form.querySelectorAll(".form__error").forEach((error) => error.remove());
      form.querySelectorAll(".form__field--error").forEach((field) => {
        field.classList.remove("form__field--error");
        field.removeAttribute("aria-invalid");
      });
    };

    form.addEventListener("submit", (event) => {
      clearErrors();
      let hasError = false;

      form.querySelectorAll("[data-validate]").forEach((field) => {
        if (!field.checkValidity()) {
          hasError = true;
          const message = field.dataset.error || field.validationMessage;
          const error = document.createElement("p");
          error.className = "form__error";
          error.textContent = message;
          field.classList.add("form__field--error");
          field.setAttribute("aria-invalid", "true");
          field.closest(".form__group").appendChild(error);
        }
      });

      if (hasError) {
        event.preventDefault();
        const firstErrorField = form.querySelector(".form__field--error");
        if (firstErrorField) {
          firstErrorField.focus();
        }
        return;
      }

      if (submitButton) {
        submitButton.disabled = true;
        submitButton.classList.add("button--loading");
        submitButton.dataset.originalText = originalButtonText;
        if (buttonLabel) {
          buttonLabel.textContent = submitButton.dataset.loadingText;
        } else {
          submitButton.textContent = submitButton.dataset.loadingText;
        }
      }
    });

    form.addEventListener("input", (event) => {
      const field = event.target;
      if (!field.matches("[data-validate]")) {
        return;
      }

      const group = field.closest(".form__group");
      const error = group.querySelector(".form__error");
      if (field.checkValidity()) {
        if (error) {
          error.remove();
        }
        field.classList.remove("form__field--error");
        field.removeAttribute("aria-invalid");
      }
    });
  });

  document.querySelectorAll("[data-toggle-password]").forEach((toggle) => {
    const targetSelector = toggle.dataset.togglePassword;
    const target = document.querySelector(targetSelector);

    if (!target) {
      return;
    }

    toggle.addEventListener("click", () => {
      const isHidden = target.getAttribute("type") === "password";
      target.setAttribute("type", isHidden ? "text" : "password");
      toggle.setAttribute("aria-pressed", String(isHidden));
      toggle.textContent = isHidden ? "Hide" : "Show";
      target.focus();
    });
  });

  const interactiveCards = document.querySelectorAll(".card--interactive");

  interactiveCards.forEach((card) => {
    const maxTilt = 10;

    const setTilt = (event) => {
      const rect = card.getBoundingClientRect();
      const x = event.clientX - rect.left;
      const y = event.clientY - rect.top;
      const centerX = rect.width / 2;
      const centerY = rect.height / 2;
      const rotateX = ((y - centerY) / centerY) * -maxTilt;
      const rotateY = ((x - centerX) / centerX) * maxTilt;

      card.style.setProperty("--tiltX", `${rotateX.toFixed(2)}deg`);
      card.style.setProperty("--tiltY", `${rotateY.toFixed(2)}deg`);
      card.style.setProperty("--lift", "-12px");
      card.dataset.tiltActive = "true";
    };

    const resetTilt = () => {
      card.style.setProperty("--tiltX", "0deg");
      card.style.setProperty("--tiltY", "0deg");
      card.style.setProperty("--lift", "0px");
      card.dataset.tiltActive = "false";
    };

    card.addEventListener("pointermove", setTilt);
    card.addEventListener("pointerleave", resetTilt);
    card.addEventListener("pointercancel", resetTilt);

    card.addEventListener("focusin", () => {
      card.style.setProperty("--lift", "-8px");
    });

    card.addEventListener("focusout", () => {
      resetTilt();
    });
  });
});
