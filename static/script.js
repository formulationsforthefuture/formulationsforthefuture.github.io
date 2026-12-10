(() => {
  const header = document.querySelector("[data-header]");
  const toggle = document.querySelector("[data-nav-toggle]");
  const mobileNav = document.querySelector("[data-mobile-nav]");

  const onScroll = () => {
    if (!header) return;
    header.classList.toggle("is-scrolled", window.scrollY > 24);
  };

  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  if (toggle && mobileNav) {
    toggle.addEventListener("click", () => {
      const open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      mobileNav.hidden = open;
    });

    mobileNav.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        toggle.setAttribute("aria-expanded", "false");
        mobileNav.hidden = true;
      });
    });
  }

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  initContours(reduceMotion);

  const reveals = document.querySelectorAll("[data-reveal]");

  if (reduceMotion || !("IntersectionObserver" in window)) {
    reveals.forEach((el) => el.classList.add("is-visible"));
    return;
  }

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    },
    { rootMargin: "0px 0px -8% 0px", threshold: 0.12 }
  );

  reveals.forEach((el) => observer.observe(el));
})();

/* Level-set contours: each basin's rings trace outward from the centre,
   and the critical point settles once its innermost ring has closed. */
function initContours(reduceMotion) {
  const rings = [...document.querySelectorAll(".contours .ring")];
  const crits = [...document.querySelectorAll(".crits .crit")];
  const sparks = [...document.querySelectorAll(".crits .spark")];
  if (!rings.length) return;

  if (reduceMotion) {
    rings.forEach((r) => r.classList.add("is-drawn"));
    crits.forEach((c) => c.classList.add("is-visible"));
    sparks.forEach((s) => s.classList.add("is-visible"));
    return;
  }

  const BASE_DELAY = 220;
  const RING_STEP = 110;

  rings.forEach((ring, i) => {
    const len = ring.getTotalLength();
    ring.style.strokeDasharray = String(len);
    ring.style.strokeDashoffset = String(len);
    ring.style.setProperty("--len", String(len));
    ring.style.animationDelay = `${BASE_DELAY + i * RING_STEP}ms`;
    window.setTimeout(() => ring.classList.add("is-drawn"), BASE_DELAY + i * RING_STEP);
  });

  crits.forEach((c, i) => {
    window.setTimeout(() => c.classList.add("is-visible"), BASE_DELAY + 260 + i * 180);
  });

  const tail = BASE_DELAY + rings.length * RING_STEP;
  sparks.forEach((s, i) => {
    window.setTimeout(() => s.classList.add("is-visible"), tail + i * 120);
  });
}
