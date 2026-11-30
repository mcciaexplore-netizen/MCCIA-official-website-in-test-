// About MCCIA: milestone photo strip + year timeline
(function () {
  const track = document.querySelector('[data-ms-track]');
  if (!track) return;
  const tiles = [...track.querySelectorAll('.ms-tile')];
  const years = [...document.querySelectorAll('.ms-yr')];
  const prev = document.querySelector('[data-prev]');
  const next = document.querySelector('[data-next]');
  if (!tiles.length) return;
  let cur = 0;

  function set(i) {
    cur = Math.max(0, Math.min(tiles.length - 1, i));
    tiles.forEach((t, n) => t.classList.toggle('on', n === cur));
    years.forEach((y, n) => {
      y.classList.toggle('on', n === cur);
      y.setAttribute('aria-selected', n === cur);
    });
    prev.disabled = cur === 0;
    next.disabled = cur === tiles.length - 1;
    const pad = parseFloat(getComputedStyle(track).paddingLeft) || 0;
    track.scrollTo({ left: tiles[cur].offsetLeft - pad, behavior: 'smooth' });
    const yr = years[cur];
    if (yr && yr.parentElement.scrollWidth > yr.parentElement.clientWidth) {
      yr.parentElement.scrollTo({ left: yr.offsetLeft - (yr.parentElement.clientWidth - yr.offsetWidth) / 2, behavior: 'smooth' });
    }
  }

  tiles.forEach((t, n) => t.addEventListener('click', () => set(n)));
  years.forEach((y, n) => y.addEventListener('click', () => set(n)));
  prev.addEventListener('click', () => set(cur - 1));
  next.addEventListener('click', () => set(cur + 1));
  set(0);
})();
