document.addEventListener("DOMContentLoaded", () => {
  const shell = document.querySelector("#site-shell");
  const path = window.location.pathname;
  const isHome = path === "/";
  const isDaily = path.startsWith("/daily/");
  const isGreetings = path.startsWith("/vitannia/");
  const isCalculators = path.startsWith("/kalkuliatory/");
  const isEntertainment = path.startsWith("/rozvahy/");
  const isPublications = path.startsWith("/publications/") || path.startsWith("/articles/");

  if (shell) {
    shell.innerHTML = `
      <header class="site-header">
        <button class="menu-toggle" type="button" aria-label="Відкрити меню" aria-expanded="false" aria-controls="side-menu">
          <span></span><span></span><span></span>
        </button>
        <a class="brand" href="/" aria-label="МурЧо — головна"><span>Мур</span><span>Чо</span></a>
      </header>
      <div class="menu-backdrop" hidden></div>
      <nav class="side-menu" id="side-menu" aria-label="Головна навігація" hidden>
        <a class="menu-link ${isHome ? "active" : ""}" href="/">
          <svg class="menu-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z"/></svg>
          <span>Головна</span>
        </a>
        <a class="menu-link ${isDaily ? "active" : ""}" href="/daily/">
          <svg class="menu-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4M17 3v4M3 10h18M8 14h3M8 17h3M15 14h2M15 17h2"/></svg>
          <span>На кожен день</span>
        </a>
        <a class="menu-link ${isGreetings ? "active" : ""}" href="/vitannia/">
          <svg class="menu-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="3" y="9" width="18" height="12" rx="2"/><path d="M12 9v12M3 13h18M12 9C7 9 5 7 6 5c1-2 4-1 6 4Zm0 0c5 0 7-2 6-4-1-2-4-1-6 4Z"/></svg>
          <span>Привітання</span>
        </a>
        <a class="menu-link ${isCalculators ? "active" : ""}" href="/kalkuliatory/">
          <svg class="menu-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="4" y="2" width="16" height="20" rx="2"/><path d="M7 6h10v4H7zM8 14h1M12 14h1M16 14h1M8 18h1M12 18h1M16 18h1"/></svg>
          <span>Калькулятори</span>
        </a>
        <a class="menu-link ${path.startsWith("/kody-pomylok/") ? "active" : ""}" href="/kody-pomylok/pralni-mashyny/">
          <svg class="menu-icon" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="2" width="16" height="20" rx="2"/><path d="M4 7h16M7 4.5h1M11 4.5h1"/><circle cx="12" cy="14" r="4.5"/></svg>
          <span>Коди помилок</span>
        </a>
        <details class="menu-group" ${isEntertainment ? "open" : ""}>
          <summary>Розваги</summary>
          <div class="submenu">
            <a href="/rozvahy/">Усі розваги</a>
            <a href="/rozvahy/vypadkovi-chysla/">Генератор випадкових чисел</a>
            <a href="/rozvahy/tak-chy-ni/">Так чи ні?</a>
            <a href="/rozvahy/khto-pershyi/">Хто перший?</a>
            <a href="/rozvahy/henerator-nikiv/">Генератор нікнеймів</a>
          </div>
        </details>
        <details class="menu-group" ${path.startsWith("/mifolohiia/") ? "open" : ""}>
          <summary>Міфологія</summary>
          <div class="submenu">
            <a href="/mifolohiia/">Усі міфи й легенди</a>
            <a href="/mifolohiia/ukrainska/">Українська міфологія</a>
            <a href="/mifolohiia/hretska/">Грецька міфологія</a>
          </div>
        </details>
        <details class="menu-group" ${path.startsWith("/osvita/") ? "open" : ""}>
          <summary>Освіта</summary>
          <div class="submenu">
            <a href="/osvita/istoriia-ukrainy/">Історія України</a>
            <a href="/osvita/matematyka/">Математика</a>
            <a href="/osvita/fizyka/">Фізика</a>
            <a href="/osvita/ekonomika/">Економіка</a>
          </div>
        </details>
        <details class="menu-group" ${isPublications ? "open" : ""}>
          <summary>Публікації</summary>
          <div class="submenu">
            <a href="/publications/science/">Наука</a>
            <a href="/publications/technology/">Технології</a>
            <a href="/publications/history/">Історія</a>
            <a href="/publications/suspilstvo/">Суспільство</a>
            <a href="/publications/religion/">Релігія</a>
          </div>
        </details>
      </nav>
    `;
  }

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
