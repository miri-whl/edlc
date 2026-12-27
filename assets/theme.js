// The light and dark switch, and the site's only script. It loads in the head,
// so a saved choice applies before the page draws. Without it, or before a
// reader chooses, the page follows the system setting.
(() => {
  const KEY = "edlc-theme";
  const root = document.documentElement;
  const system = matchMedia("(prefers-color-scheme: dark)");
  const isDark = () => (root.dataset.theme ? root.dataset.theme === "dark" : system.matches);

  // Storage can be blocked. The switch then lasts for the current page only.
  try {
    const saved = localStorage.getItem(KEY);
    if (saved === "light" || saved === "dark") root.dataset.theme = saved;
  } catch {}

  document.addEventListener("DOMContentLoaded", () => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "theme";
    const label = () => { button.textContent = isDark() ? "Light mode" : "Dark mode"; };
    button.addEventListener("click", () => {
      root.dataset.theme = isDark() ? "light" : "dark";
      try { localStorage.setItem(KEY, root.dataset.theme); } catch {}
      label();
    });
    system.addEventListener("change", label);
    label();
    document.querySelector("header.site .brand").after(button);
  });
})();
