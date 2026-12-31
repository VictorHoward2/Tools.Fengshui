(() => {
  const root = document.documentElement;
  const hero = document.querySelector(".hero");
  const sky = document.querySelector(".hero-sky");
  const motionControl = document.querySelector("#motion-switch");
  const header = document.querySelector(".site-header");
  const progress = document.querySelector(".page-progress");
  const sections = [
    ["#birth-link", "#lap-la-so"],
    ["#reading-nav", "#luan-giai"],
    ["#guide-link", "#huong-dan"],
  ].map(([link, section]) => [document.querySelector(link), document.querySelector(section)]);
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
  const preference = "thienban-motion";
  let selectedMotion;
  let scrollFrame = 0;
  let pointerFrame = 0;
  let pointer;

  try {
    selectedMotion = localStorage.getItem(preference);
  } catch {
    selectedMotion = null;
  }

  function clearPointer() {
    cancelAnimationFrame(pointerFrame);
    pointerFrame = 0;
    hero.style.removeProperty("--orbit-x");
    hero.style.removeProperty("--orbit-y");
  }

  function setMotion() {
    const enabled = selectedMotion ? selectedMotion === "on" : !reducedMotion.matches;
    root.dataset.motion = enabled ? "on" : "off";
    motionControl.setAttribute("aria-pressed", String(enabled));
    if (!enabled) clearPointer();
  }

  motionControl.addEventListener("click", () => {
    selectedMotion = root.dataset.motion === "on" ? "off" : "on";
    try {
      localStorage.setItem(preference, selectedMotion);
    } catch {
      // Keep the current setting for this tab when storage is unavailable.
    }
    setMotion();
  });
  reducedMotion.addEventListener("change", setMotion);
  setMotion();
  motionControl.hidden = false;

  const sparks = [
    [49, 20, 2], [57, 26, 3], [65, 12, 2], [71, 18, 2], [75, 7, 2],
    [88, 14, 3], [93, 24, 2], [96, 46, 2], [57, 51, 2], [63, 73, 2],
    [82, 82, 3], [90, 70, 2], [71, 87, 2], [95, 84, 2],
  ];
  for (const [order, [x, y, size]] of sparks.entries()) {
    const spark = document.createElement("i");
    spark.className = "spark";
    spark.style.setProperty("--x", `${x}%`);
    spark.style.setProperty("--y", `${y}%`);
    spark.style.setProperty("--size", `${size}px`);
    spark.style.setProperty("--delay", `-${order * .45}s`);
    spark.style.setProperty("--duration", `${4 + order % 5}s`);
    sky.append(spark);
  }

  if ("IntersectionObserver" in window) {
    const skyObserver = new IntersectionObserver(([entry]) => {
      hero.classList.toggle("is-outside", !entry.isIntersecting);
      if (!entry.isIntersecting) clearPointer();
    });
    skyObserver.observe(hero);
  }

  hero.addEventListener("pointermove", (event) => {
    if (!finePointer.matches || root.dataset.motion !== "on") return;
    pointer = event;
    if (pointerFrame) return;

    pointerFrame = requestAnimationFrame(() => {
      pointerFrame = 0;
      const bounds = hero.getBoundingClientRect();
      const x = (pointer.clientX - bounds.left) / bounds.width - .5;
      const y = (pointer.clientY - bounds.top) / bounds.height - .5;
      hero.style.setProperty("--orbit-x", `${(x * 19).toFixed(1)}px`);
      hero.style.setProperty("--orbit-y", `${(y * 13).toFixed(1)}px`);
    });
  }, { passive: true });
  hero.addEventListener("pointerleave", clearPointer);

  function reflectScroll() {
    if (scrollFrame) return;
    scrollFrame = requestAnimationFrame(() => {
      scrollFrame = 0;
      const scrollable = root.scrollHeight - window.innerHeight;
      const fraction = scrollable > 0 ? Math.min(1, Math.max(0, window.scrollY / scrollable)) : 0;
      progress.style.setProperty("--page-progress", fraction.toFixed(4));

      let active = sections[0][0];
      for (const [link, section] of sections) {
        if (!section.hidden && section.getBoundingClientRect().top <= header.offsetHeight + 36) {
          active = link;
        }
      }
      for (const [link] of sections) {
        if (link === active) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      }
    });
  }
  window.addEventListener("scroll", reflectScroll, { passive: true });
  window.addEventListener("resize", reflectScroll);
  if ("ResizeObserver" in window) new ResizeObserver(reflectScroll).observe(document.querySelector("main"));
  reflectScroll();
})();
