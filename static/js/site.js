/* ============================================================
   Pangolin Journeys — shared interactions
   Header scroll state, mobile nav, scroll reveal.
   ============================================================ */

/* ---- Header: transparent → solid on scroll (overlay heroes only) ---- */
(function () {
  const header = document.getElementById('site-header');
  if (!header) return;
  const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 48);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });
})();

/* ---- Mobile nav toggle ---- */
(function () {
  const nav = document.getElementById('mobile-nav');
  const burger = document.getElementById('burger-btn');
  const close = document.getElementById('mobile-nav-close');
  if (!nav) return;
  const open = () => { nav.classList.add('is-open'); document.body.classList.add('nav-open'); nav.setAttribute('aria-hidden', 'false'); document.body.style.overflow = 'hidden'; };
  const shut = () => { nav.classList.remove('is-open'); document.body.classList.remove('nav-open'); nav.setAttribute('aria-hidden', 'true'); document.body.style.overflow = ''; };
  if (burger) burger.addEventListener('click', open);
  if (close)  close.addEventListener('click', shut);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') shut(); });
  nav.querySelectorAll('a').forEach(a => a.addEventListener('click', shut));
})();

/* ---- Carousels (optional, only where present) ---- */
function initCarousel(trackId, prevId, nextId) {
  const track = document.getElementById(trackId);
  const prev  = document.getElementById(prevId);
  const next  = document.getElementById(nextId);
  if (!track || !prev || !next) return;
  const scrollBy = () => {
    const card = track.querySelector('[class*="-card"]');
    if (!card) return 0;
    return card.offsetWidth + parseInt(getComputedStyle(track).gap || 16, 10);
  };
  prev.addEventListener('click', () => track.scrollBy({ left: -scrollBy() * 2, behavior: 'smooth' }));
  next.addEventListener('click', () => track.scrollBy({ left:  scrollBy() * 2, behavior: 'smooth' }));
}
window.initCarousel = initCarousel;

/* ---- Scroll reveal (position-based, motion-aware) ---- */
(function () {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) return;

  const items = [];
  document.querySelectorAll('.reveal').forEach(el => items.push({ el, done: false }));
  document.querySelectorAll('.reveal-fade').forEach((el, i) => items.push({ el, done: false, delay: Math.min(i % 6, 5) * 60 }));

  const check = () => {
    const trigger = window.innerHeight * 0.9;
    for (const item of items) {
      if (!item.done && item.el.getBoundingClientRect().top < trigger) {
        item.done = true;
        if (item.delay) setTimeout(() => item.el.classList.add('is-visible'), item.delay);
        else item.el.classList.add('is-visible');
      }
    }
  };

  let ticking = false;
  window.addEventListener('scroll', () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => { check(); ticking = false; });
  }, { passive: true });
  window.addEventListener('resize', check, { passive: true });
  check();
})();
