(function () {
  'use strict';
  const $ = (s, c) => (c || document).querySelector(s);
  const $$ = (s, c) => Array.from((c || document).querySelectorAll(s));
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Navbar kiik bainhira scroll + butaun ba leten
  const nav = $('#mainNav'), top = $('#toTop');
  const onScroll = () => {
    nav && nav.classList.toggle('scrolled', window.scrollY > 20);
    top && top.classList.toggle('show', window.scrollY > 400);
  };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  top && top.addEventListener('click', () => window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }));

  // Reveal bainhira scroll + count-up
  function countUp(el) {
    const end = parseInt(el.dataset.count, 10) || 0;
    if (reduce || end === 0) { el.textContent = end; return; }
    const t0 = performance.now(), dur = 1200;
    (function step(t) {
      const p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(end * e);
      if (p < 1) requestAnimationFrame(step);
    })(t0);
  }
  const io = 'IntersectionObserver' in window ? new IntersectionObserver((entries) => {
    entries.forEach((en) => {
      if (!en.isIntersecting) return;
      en.target.classList.add('in');
      $$('[data-count]', en.target).forEach(countUp);
      io.unobserve(en.target);
    });
  }, { threshold: .12 }) : null;
  $$('.reveal').forEach((el) => io ? io.observe(el) : el.classList.add('in'));

  // Efeitu hakerek profisaun
  const typed = $('#typed');
  if (typed) {
    const words = (typed.dataset.roles || '').split('|').map((w) => w.trim()).filter(Boolean);
    if (words.length && !reduce) {
      let w = 0, c = 0, del = false;
      (function tick() {
        const word = words[w];
        typed.textContent = word.slice(0, c);
        if (!del && c === word.length) { del = true; return setTimeout(tick, 1600); }
        if (del && c === 0) { del = false; w = (w + 1) % words.length; }
        c += del ? -1 : 1;
        setTimeout(tick, del ? 35 : 80);
      })();
    } else if (words.length) { typed.textContent = words[0]; }
  }

  // Ripple iha butaun
  document.addEventListener('click', (ev) => {
    const b = ev.target.closest('.ripple'); if (!b) return;
    const r = b.getBoundingClientRect(), d = Math.max(r.width, r.height), s = document.createElement('span');
    s.className = 'rip';
    s.style.cssText = `width:${d}px;height:${d}px;left:${ev.clientX - r.left - d / 2}px;top:${ev.clientY - r.top - d / 2}px`;
    b.appendChild(s); setTimeout(() => s.remove(), 650);
  });

  // Filtru projetu tuir teknolojia
  const chips = $$('.chip[data-tech]');
  chips.forEach((chip) => chip.addEventListener('click', () => {
    chips.forEach((c) => c.classList.toggle('on', c === chip));
    const t = chip.dataset.tech;
    $$('.proj-col').forEach((col) => {
      const techs = (col.dataset.tech || '').split('|');
      col.classList.toggle('hide', t !== 'hotu' && !techs.includes(t));
    });
  }));

  // Taka alerta automátiku
  const fm = $('.flash-msg');
  fm && setTimeout(() => { try { bootstrap.Alert.getOrCreateInstance(fm).close(); } catch (e) {} }, 5000);
})();
