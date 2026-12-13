document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-show-on-load='true']").forEach((modalElement) => {
    if (window.bootstrap?.Modal) {
      window.bootstrap.Modal.getOrCreateInstance(modalElement).show();
    }
  });

  document.querySelectorAll("[data-password-toggle]").forEach((button) => {
    const inputId = button.getAttribute("data-password-toggle");
    const input = inputId ? document.getElementById(inputId) : null;
    if (!(input instanceof HTMLInputElement)) return;

    button.addEventListener("click", () => {
      const isVisible = input.type === "text";
      input.type = isVisible ? "password" : "text";
      const label = isVisible ? button.dataset.showLabel : button.dataset.hideLabel;
      button.setAttribute("aria-label", label);
      button.setAttribute("title", label);
      button.setAttribute("aria-pressed", String(!isVisible));
      const icon = button.querySelector("i");
      icon.classList.toggle("bi-eye", !isVisible);
      icon.classList.toggle("bi-eye-slash", isVisible);
    });

    button.hidden = false;
  });

  const sidebar = document.getElementById("portalSidebar");
  const menuToggle = document.querySelector(".menu-toggle");
  if (!sidebar || !menuToggle) return;

  menuToggle.addEventListener("click", () => {
    const isOpen = sidebar.classList.toggle("is-open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
  });

  document.addEventListener("click", (event) => {
    if (!sidebar.classList.contains("is-open")) return;
    if (sidebar.contains(event.target) || menuToggle.contains(event.target)) return;
    sidebar.classList.remove("is-open");
    menuToggle.setAttribute("aria-expanded", "false");
  });

  document.querySelectorAll("[data-bs-target='#renameModal']").forEach((button) => {
    button.addEventListener("click", () => {
      const fileId = button.dataset.fileId;
      const fileName = button.dataset.fileName || "";
      const form = document.getElementById("renameForm");
      const nameInput = document.getElementById("renameName");
      if (form) form.action = `/files/${fileId}/rename`;
      if (nameInput) nameInput.value = fileName;
    });
  });

  document.querySelectorAll("[data-bs-target='#deleteModal']").forEach((button) => {
    button.addEventListener("click", () => {
      const fileId = button.dataset.fileId;
      const fileName = button.dataset.fileName || "";
      const form = document.getElementById("deleteForm");
      const name = document.getElementById("deleteFileName");
      if (form) form.action = `/files/${fileId}/delete`;
      if (name) name.textContent = fileName;
    });
  });
});
