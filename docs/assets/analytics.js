// Google Analytics, only on the live site and only after a reader allows it.
// The page's <script> tag carries the measurement ID and the live host, both
// from site.toml. Until the reader allows it, nothing is sent to Google.
(() => {
  const KEY = "edlc-analytics";
  const { id, host } = document.currentScript.dataset;
  if (location.hostname !== host) return;

  // Storage can be blocked. The choice then lasts for the current page only.
  const saved = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
  const save = (choice) => { try { localStorage.setItem(KEY, choice); } catch {} };

  const start = () => {
    window[`ga-disable-${id}`] = false;
    if (window.dataLayer) return;
    window.dataLayer = [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", id, { allow_google_signals: false, allow_ad_personalization_signals: false });
    const script = document.createElement("script");
    script.async = true;
    script.src = `https://www.googletagmanager.com/gtag/js?id=${id}`;
    document.head.append(script);
  };

  const stop = () => {
    window[`ga-disable-${id}`] = true;
    for (const cookie of document.cookie.split("; ")) {
      const name = cookie.split("=")[0];
      if (!name.startsWith("_ga")) continue;
      document.cookie = `${name}=; Max-Age=0; path=/`;
      document.cookie = `${name}=; Max-Age=0; path=/; domain=${host}`;
    }
  };

  const ask = () => {
    if (document.querySelector(".consent")) return;
    const bar = document.createElement("section");
    bar.className = "consent";
    bar.setAttribute("aria-label", "Analytics choice");
    const text = document.createElement("p");
    text.textContent = "May we use Google Analytics to count visits? It sets cookies.";
    const choice = (label, value, act) => {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = label;
      button.addEventListener("click", () => { save(value); bar.remove(); act(); });
      return button;
    };
    bar.append(text, choice("Allow", "yes", start), choice("No thanks", "no", stop));
    document.body.append(bar);
  };

  // The footer's button lets a reader change their mind.
  const change = document.querySelector("footer.site .analytics");
  change.hidden = false;
  change.querySelector("button").addEventListener("click", ask);

  if (saved() === "yes") start();
  else if (saved() !== "no") ask();
})();
