document.addEventListener("DOMContentLoaded", () => {
  const button = document.querySelector(".menu-toggle");
  const menu = document.querySelector(".side-menu");
  const backdrop = document.querySelector(".menu-backdrop");

  if (!button || !menu || !backdrop) return;

  const closeMenu = () => {
    button.setAttribute("aria-expanded", "false");
    button.setAttribute("aria-label", "Відкрити меню");
    menu.hidden = true;
    backdrop.hidden = true;
  };

  button.addEventListener("click", () => {
    const isOpen = button.getAttribute("aria-expanded") === "true";
    button.setAttribute("aria-expanded", String(!isOpen));
    button.setAttribute("aria-label", isOpen ? "Відкрити меню" : "Закрити меню");
    menu.hidden = isOpen;
    backdrop.hidden = isOpen;
  });

  backdrop.addEventListener("click", closeMenu);
  document.addEventListener("keydown", event => {
    if (event.key === "Escape") closeMenu();
  });
});
