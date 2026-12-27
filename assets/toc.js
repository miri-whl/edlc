// The "On this page" list. It is built from the page's h2 headings, so it
// always matches them, and it marks the section being read. style.css shows it
// only where the screen has room for a third column.
(() => {
  const heads = [...document.querySelectorAll("main h2[id]")];
  if (heads.length < 3) return;

  const nav = document.createElement("nav");
  nav.className = "toc";
  nav.setAttribute("aria-labelledby", "toc-title");
  const title = document.createElement("p");
  title.id = "toc-title";
  title.textContent = "On this page";
  const list = document.createElement("ul");
  const links = heads.map((head) => {
    const link = document.createElement("a");
    link.href = `#${head.id}`;
    const copy = head.cloneNode(true);
    copy.querySelectorAll(".tag").forEach((tag) => tag.remove());
    link.textContent = copy.textContent.trim();
    const item = document.createElement("li");
    item.append(link);
    list.append(item);
    return link;
  });
  nav.append(title, list);
  document.querySelector("main").after(nav);

  // The current section is the last heading above the top quarter of the
  // window. A section near the end cannot scroll that far, so a clicked link
  // stays marked until the reader scrolls again.
  let clicked = null;
  const mark = () => {
    const above = heads.filter((head) => head.getBoundingClientRect().top <= innerHeight / 4);
    const current = clicked ?? Math.max(above.length - 1, 0);
    links.forEach((link, i) => {
      if (i === current) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });
  };
  links.forEach((link, i) => link.addEventListener("click", () => { clicked = i; mark(); }));
  for (const type of ["wheel", "touchmove", "keydown", "pointerdown"]) {
    addEventListener(type, () => { clicked = null; }, { passive: true });
  }
  addEventListener("scroll", mark, { passive: true });
  addEventListener("resize", mark);
  mark();
})();
