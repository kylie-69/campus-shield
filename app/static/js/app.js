document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-count-input]").forEach((field) => {
    const outputId = field.dataset.countOutput;
    const output = outputId ? document.getElementById(outputId) : null;
    const max = Number(field.getAttribute("maxlength")) || 0;
    const updateCount = () => {
      if (output) output.textContent = `${field.value.length} / ${max}`;
    };
    field.addEventListener("input", updateCount);
    updateCount();
  });

  const reportForm = document.querySelector("[data-report-form]");
  if (reportForm) {
    const messageField = reportForm.querySelector("#message_content");
    const urlField = reportForm.querySelector("#suspicious_url");

    if (messageField) {
      messageField.addEventListener("input", () => {
        messageField.setCustomValidity(
          messageField.value.trim() ? "" : "Please enter the suspicious message or describe it."
        );
      });
    }

    if (urlField) {
      const validateUrl = () => {
        const value = urlField.value.trim();
        if (!value) {
          urlField.setCustomValidity("");
          return;
        }
        try {
          const parsed = new URL(value);
          const valid = parsed.protocol === "http:" || parsed.protocol === "https:";
          urlField.setCustomValidity(valid ? "" : "Only HTTP or HTTPS links are accepted.");
        } catch {
          urlField.setCustomValidity("Enter a complete link beginning with http:// or https://.");
        }
      };
      urlField.addEventListener("input", validateUrl);
      urlField.addEventListener("change", validateUrl);
    }

    reportForm.addEventListener("submit", (event) => {
      if (messageField && !messageField.value.trim()) {
        messageField.setCustomValidity("Please enter the suspicious message or describe it.");
        messageField.reportValidity();
        event.preventDefault();
      }
      if (urlField) {
        urlField.dispatchEvent(new Event("change"));
        if (!urlField.checkValidity()) {
          urlField.reportValidity();
          event.preventDefault();
        }
      }
    });
  }

  document.querySelectorAll("[data-copy-target]").forEach((button) => {
    button.addEventListener("click", async () => {
      const target = document.getElementById(button.dataset.copyTarget);
      const feedback = button.dataset.copyFeedback
        ? document.getElementById(button.dataset.copyFeedback)
        : null;
      if (!target) return;

      const value = target.textContent.trim();
      try {
        await navigator.clipboard.writeText(value);
        if (feedback) feedback.textContent = "Copied to clipboard.";
      } catch {
        const range = document.createRange();
        range.selectNodeContents(target);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        if (feedback) feedback.textContent = "Select the highlighted code and copy it.";
      }
    });
  });

  document.querySelectorAll("[data-review-form]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const status = form.querySelector("[name='status']");
      if (status && status.value === "Fraudulent") {
        const confirmed = window.confirm(
          "Publish this report as a verified fraudulent alert?"
        );
        if (!confirmed) event.preventDefault();
      }
    });
  });
});
