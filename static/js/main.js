// ---------- Mobile navigation ----------
const toggle = document.querySelector('.nav-toggle');
const nav = document.getElementById('main-nav');
if (toggle && nav) {
  const setNav = (open) => {
    nav.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', open);
    document.body.classList.toggle('nav-locked', open && matchMedia('(max-width: 1100px)').matches);
    if (!open) nav.querySelectorAll('.nav-item.open').forEach((i) => i.classList.remove('open'));
  };
  toggle.addEventListener('click', () => setNav(!nav.classList.contains('open')));
  // close on outside tap, Escape, choosing a link, or growing back to desktop width
  document.addEventListener('click', (e) => { if (nav.classList.contains('open') && !nav.contains(e.target) && !toggle.contains(e.target)) setNav(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && nav.classList.contains('open')) { setNav(false); toggle.focus(); } });
  nav.addEventListener('click', (e) => { const a = e.target.closest('a[href]'); if (a && a.getAttribute('href') !== '#' && !a.classList.contains('has-caret')) setNav(false); });
  matchMedia('(min-width: 1101px)').addEventListener('change', (m) => { if (m.matches) setNav(false); });
}

// mark the current page in the nav
(function () {
  const here = location.pathname.replace(/\/$/, '') || '/';
  document.querySelectorAll('.main-nav a[href]').forEach((a) => {
    const h = a.getAttribute('href'); if (!h || h === '#') return;
    const p = h.replace(/\/$/, '') || '/';
    if (p !== '/' && (here === p || here.startsWith(p + '/'))) {
      a.setAttribute('aria-current', 'page');
      const it = a.closest('.nav-item'); if (it) it.classList.add('is-current');
    }
  });
})();

// ---------- Header dropdown (About Us) ----------
document.querySelectorAll('.nav-item.has-sub').forEach((item) => {
  const trigger = item.querySelector(':scope > a');
  const setOpen = (open) => { item.classList.toggle('open', open); trigger.setAttribute('aria-expanded', open); };
  trigger.addEventListener('click', (e) => { e.preventDefault(); setOpen(!item.classList.contains('open')); });
  document.addEventListener('click', (e) => { if (!item.contains(e.target)) setOpen(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setOpen(false); });
});

// ---------- Members carousel: arrow scrolls forward, hides once the last member is in view ----------
document.querySelectorAll('.carousel').forEach((c) => {
  const track = c.querySelector('[data-track]');
  const next = c.querySelector('[data-next]');
  if (!track || !next || track.hasAttribute('data-stories')) return;
  const update = () => {
    next.hidden = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
  };
  next.addEventListener('click', () => {
    track.scrollBy({ left: track.clientWidth * 0.6, behavior: 'smooth' });
  });
  track.addEventListener('scroll', update, { passive: true });
  window.addEventListener('resize', update);
  update();
});

// ---------- Stories ----------
(function stories() {
  const track = document.querySelector('[data-stories]');
  const dataEl = document.getElementById('story-data');
  if (!track || !dataEl) return;

  const groups = JSON.parse(dataEl.textContent);
  const byId = Object.fromEntries(groups.map((g) => [g.id, g]));
  const order = groups.filter((g) => g.stories.length).map((g) => g.id);

  // seen state (per browser)
  const KEY = 'mccia_seen_stories';
  let seen = new Set();
  try { seen = new Set(JSON.parse(localStorage.getItem(KEY) || '[]')); } catch (e) {}
  const saveSeen = () => { try { localStorage.setItem(KEY, JSON.stringify([...seen])); } catch (e) {} };
  const hasUnseen = (g) => g.stories.some((s) => !seen.has(s.id));
  function refreshRings() {
    document.querySelectorAll('.story-item').forEach((li) => {
      const g = byId[li.dataset.group];
      li.classList.toggle('has-new', !!g && g.stories.length > 0 && hasUnseen(g));
    });
  }
  refreshRings();

  // --- arrow: scroll the row forward (to the right); hidden once the last story is in view ---
  const next = track.parentElement.querySelector('[data-next]');
  function updateArrow() {
    if (!next) return;
    const atEnd = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
    next.hidden = atEnd;
  }
  if (next) next.addEventListener('click', () => {
    track.scrollBy({ left: track.clientWidth * 0.6, behavior: 'smooth' });
  });
  track.addEventListener('scroll', updateArrow, { passive: true });
  window.addEventListener('resize', updateArrow);
  updateArrow();

  // --- viewer ---
  const viewer = document.getElementById('story-viewer');
  const bars = document.getElementById('sv-bars');
  const img = document.getElementById('sv-img');
  const cover = document.getElementById('sv-cover');
  const title = document.getElementById('sv-title');
  const cap = document.getElementById('sv-caption');
  const link = document.getElementById('sv-link');
  const DURATION = 5000;
  let cur = null, idx = 0, elapsed = 0, lastT = 0, raf = 0, pressed = false, opener = null;

  function show(gid, i) {
    cur = byId[gid]; idx = i; elapsed = 0;
    const s = cur.stories[idx];
    seen.add(s.id); saveSeen();
    img.src = s.image; img.alt = s.caption || cur.title;
    cover.src = cur.cover; title.textContent = cur.title;
    cap.textContent = s.caption;
    if (s.link) { link.href = s.link; link.hidden = false; } else { link.hidden = true; }
    bars.innerHTML = cur.stories.map((_, n) => '<i><b style="width:' + (n < idx ? 100 : 0) + '%"></b></i>').join('');
  }
  function loop(t) {
    if (!lastT) lastT = t;
    if (!pressed) elapsed += t - lastT;
    lastT = t;
    const b = bars.children[idx] && bars.children[idx].firstChild;
    if (b) b.style.width = Math.min(100, (elapsed / DURATION) * 100) + '%';
    if (elapsed >= DURATION) { goNext(); }
    raf = requestAnimationFrame(loop);
  }
  function open(gid, from) {
    const g = byId[gid];
    if (!g || !g.stories.length) return;
    opener = from || null;
    let i = g.stories.findIndex((s) => !seen.has(s.id));
    show(gid, i < 0 ? 0 : i);
    viewer.hidden = false;
    document.body.style.overflow = 'hidden';
    document.getElementById('sv-close').focus();
    lastT = 0; cancelAnimationFrame(raf); raf = requestAnimationFrame(loop);
  }
  function close() {
    viewer.hidden = true;
    document.body.style.overflow = '';
    cancelAnimationFrame(raf);
    refreshRings();
    if (opener) opener.focus();
  }
  function goNext() {
    if (idx + 1 < cur.stories.length) return show(cur.id, idx + 1), (lastT = 0);
    const n = order.indexOf(cur.id);
    if (n >= 0 && n + 1 < order.length) { show(order[n + 1], 0); lastT = 0; } else close();
  }
  function goPrev() {
    if (idx > 0) { show(cur.id, idx - 1); lastT = 0; return; }
    const n = order.indexOf(cur.id);
    if (n > 0) { const pg = byId[order[n - 1]]; show(pg.id, pg.stories.length - 1); lastT = 0; } else { elapsed = 0; }
  }

  track.addEventListener('click', (e) => {
    const btn = e.target.closest('.story-btn');
    if (btn && !btn.disabled) open(Number(btn.dataset.group), btn);
  });
  document.getElementById('sv-close').addEventListener('click', close);
  document.getElementById('sv-next').addEventListener('click', goNext);
  document.getElementById('sv-prev').addEventListener('click', goPrev);
  ['pointerdown'].forEach((ev) => viewer.addEventListener(ev, (e) => { if (e.target.classList.contains('sv-zone')) pressed = true; }));
  ['pointerup', 'pointercancel', 'pointerleave'].forEach((ev) => viewer.addEventListener(ev, () => { pressed = false; }));
  viewer.addEventListener('click', (e) => { if (e.target === viewer) close(); });
  document.addEventListener('keydown', (e) => {
    if (viewer.hidden) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowRight') goNext();
    if (e.key === 'ArrowLeft') goPrev();
  });
})();

// ---------- Newsletter form -> POST /newsletter/subscribe/ ----------
const form = document.getElementById('newsletter-form');
if (form) {
  const msg = document.getElementById('newsletter-msg');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    msg.textContent = '';
    try {
      const res = await fetch(form.action, { method: 'POST', body: new FormData(form) });
      const data = await res.json();
      if (data.ok) {
        msg.textContent = data.message;
        form.reset();
      } else {
        msg.textContent = Object.values(data.errors).join(' ');
      }
    } catch (err) {
      msg.textContent = 'Something went wrong. Please try again.';
    }
  });
}

// ---------- Nested submenu (Media > Past Events) ----------
document.querySelectorAll('.sub-item').forEach((item) => {
  const trigger = item.querySelector(':scope > a');
  trigger.addEventListener('click', (e) => {
    e.preventDefault();
    const open = !item.classList.contains('open');
    item.classList.toggle('open', open);
    trigger.setAttribute('aria-expanded', open);
  });
});

// ---------- Home: Latest Updates (banner and text list stay in sync) ----------
(function () {
  const box = document.querySelector('[data-updates]');
  if (!box) return;
  const slides = [...box.querySelectorAll('.up-slide')];
  const items = [...box.querySelectorAll('.up-item')];  // includes ticker clones; data-i links each to its slide
  const dots = [...box.querySelectorAll('.up-dot')];
  const list = box.querySelector('[data-uplist]');
  if (slides.length < 2) return;
  let cur = 0, timer = null;
  function show(i) {
    cur = (i + slides.length) % slides.length;
    slides.forEach((s, k) => { const on = k === cur; s.classList.toggle('is-active', on); s.setAttribute('aria-hidden', on ? 'false' : 'true'); s.tabIndex = on ? 0 : -1; });
    items.forEach((s) => s.classList.toggle('is-active', +s.dataset.i === cur));
    dots.forEach((s, k) => s.classList.toggle('is-active', k === cur));
  }
  const start = () => { stop(); if (!matchMedia('(prefers-reduced-motion: reduce)').matches) timer = setInterval(() => show(cur + 1), 5000); };
  const stop = () => { if (timer) clearInterval(timer); timer = null; };
  [...items, ...dots].forEach((el) => {
    el.addEventListener('click', () => { show(+el.dataset.i); start(); });
  });
  items.forEach((el) => el.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); show(+el.dataset.i); } }));
  box.addEventListener('mouseenter', stop); box.addEventListener('mouseleave', start);
  box.addEventListener('focusin', stop); box.addEventListener('focusout', start);
  start();
})();

// ---------- Home: tagline word rotation ("We Analyze." -> "We Network." ...) ----------
(function () {
  const words = [...document.querySelectorAll('.tag-words > span')];
  if (words.length < 2 || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let i = 0;
  setInterval(() => {
    const out = words[i]; i = (i + 1) % words.length; const on = words[i];
    out.classList.remove('is-on'); out.classList.add('is-out');
    on.classList.remove('is-out'); on.classList.add('is-on');
    setTimeout(() => { out.classList.remove('is-out'); }, 700);
  }, 1500);
})();


// ---------- Floating chat button ----------
(function () {
  const fab = document.querySelector('[data-chat]'), panel = document.getElementById('chat-panel');
  if (!fab || !panel) return;
  const set = (open) => {
    panel.hidden = !open; fab.setAttribute('aria-expanded', String(open));
    const f = panel.querySelector('iframe[data-src]'); if (open && f && !f.src) f.src = f.dataset.src;
  };
  fab.addEventListener('click', () => set(panel.hidden));
  panel.querySelector('[data-chat-close]').addEventListener('click', () => { set(false); fab.focus(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !panel.hidden) set(false); });
  const f = document.getElementById('cn-form'), m = document.getElementById('cn-msg');
  if (f) {
    f.elements.preferred_date.min = new Date().toISOString().slice(0, 10);
    f.addEventListener('submit', (e) => {
      e.preventDefault();
      f.querySelectorAll('.err').forEach((x) => x.classList.remove('err'));
      const dv = f.elements.preferred_date.value;
      if (dv) { const x = new Date(dv + 'T00:00'), n = Math.ceil(x.getDate() / 7), w = x.getDay(), mmdd = dv.slice(5);
        if (w === 0 || (w === 6 && n !== 1 && n !== 3) || ['01-01','01-26','05-01','08-15','10-02','12-25'].includes(mmdd)) {
          f.elements.preferred_date.classList.add('err'); m.className = 'cn-msg bad'; m.textContent = 'Sundays, 2nd/4th/5th Saturdays and MCCIA holidays are unavailable.'; return; } }
      const bad = ['name', 'company', 'phone', 'preferred_date', 'preferred_time'].filter((k) => !f.elements[k].value.trim());
      if (bad.length) { bad.forEach((k) => f.elements[k].classList.add('err')); m.className = 'cn-msg bad'; m.textContent = 'Please fill the required fields.'; return; }
      fetch(f.action, { method: 'POST', body: new FormData(f), headers: { 'X-Requested-With': 'XMLHttpRequest' } })
        .then((r) => r.json().then((j) => [r.ok, j]))
        .then(([ok, j]) => {
          if (ok) { m.className = 'cn-msg ok'; m.textContent = j.message; f.reset(); return; }
          m.className = 'cn-msg bad'; m.textContent = Object.values(j.errors).join(' ');
          Object.keys(j.errors).forEach((k) => { if (f.elements[k]) f.elements[k].classList.add('err'); });
        })
        .catch(() => { m.className = 'cn-msg bad'; m.textContent = 'Could not send. Please try again.'; });
    });
  }
})();

// Banner titles: split on whole words, about 80% white / 20% green. One-word titles stay all white.
(function () {
  document.querySelectorAll('.pg-banner h1').forEach(function (h) {
    if (h.querySelector('br')) return;
    var words = h.textContent.replace(/\s+/g, ' ').trim().split(' ');
    if (words.length < 2) { h.textContent = words[0] || ''; return; }
    var total = words.join(' ').length, best = 1, diff = 9;
    for (var k = 1; k < words.length; k++) {
      var d = Math.abs(words.slice(0, k).join(' ').length / total - 0.8);
      if (d < diff) { diff = d; best = k; }
    }
    h.textContent = '';
    h.appendChild(document.createTextNode(words.slice(0, best).join(' ') + ' '));
    var g = document.createElement('span'); g.className = 'tt-g';
    g.textContent = words.slice(best).join(' '); h.appendChild(g);
  });
})();

// ---------- Sign-in modal ----------
(function () {
  const dlg = document.getElementById('si-dlg'); if (!dlg || !dlg.showModal) return;
  const panes = [].slice.call(dlg.querySelectorAll('.si-pane'));
  const show = (id) => panes.forEach((p) => { p.hidden = p.id !== id; });
  const clear = (f) => { f.querySelectorAll('.bad').forEach((x) => x.classList.remove('bad')); f.querySelectorAll('.si-err,.si-ok').forEach((x) => { x.textContent = ''; }); };
  document.querySelectorAll('[data-signin]').forEach((a) => a.addEventListener('click', (e) => { e.preventDefault(); show('si-login'); dlg.showModal(); }));
  dlg.querySelector('[data-si-close]').addEventListener('click', () => dlg.close());
  dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });
  dlg.querySelectorAll('[data-si-show]').forEach((b) => b.addEventListener('click', () => show(b.dataset.siShow)));
  const send = (f, done) => {
    f.addEventListener('submit', (e) => {
      e.preventDefault(); clear(f);
      fetch(f.action, { method: 'POST', body: new FormData(f), headers: { 'X-Requested-With': 'XMLHttpRequest' } })
        .then((r) => r.json().then((j) => [r.ok, j]))
        .then(([ok, j]) => {
          if (ok) return done(j, f);
          Object.keys(j.errors).forEach((k) => {
            const t = f.querySelector('[data-for=' + k + ']'); if (t) t.textContent = j.errors[k];
            if (f.elements[k]) f.elements[k].classList.add('bad');
          });
        })
        .catch(() => { const t = f.querySelector('.si-err'); if (t) t.textContent = 'Could not reach the server.'; });
    });
  };
  send(document.getElementById('si-login'), (j) => { window.location.href = j.next; });
  send(document.getElementById('si-fpw'), (j, f) => { f.querySelector('[data-ok]').textContent = j.message; });
})();
