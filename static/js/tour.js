// 360 virtual tour viewer (Pannellum). Data comes from the #tour-data JSON block.
(function () {
  const data = JSON.parse(document.getElementById('tour-data').textContent);
  const items = data.panoramas;
  if (!items.length) return;

  const PER_PAGE = 4;
  const pano = document.getElementById('panorama');
  const nameEl = document.getElementById('tv-name');
  const bookEl = document.getElementById('tv-book');
  const thumbs = document.getElementById('tv-thumbs');
  const countEl = document.getElementById('tv-count');
  const prevBtn = document.getElementById('tv-prev');
  const nextBtn = document.getElementById('tv-next');
  const sidePrev = document.getElementById('tv-side-prev');
  const sideNext = document.getElementById('tv-side-next');
  const modal = document.getElementById('tv-modal');
  const grid = document.getElementById('tv-grid');

  let index = 0, page = 1, viewer = null;
  const pages = Math.ceil(items.length / PER_PAGE);

  function thumbButton(i, extraClass) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'tv-thumb' + (i === index ? ' is-current' : '') + (extraClass ? ' ' + extraClass : '');
    b.setAttribute('aria-label', items[i].name);
    const img = document.createElement('img');
    img.src = items[i].thumb; img.alt = ''; img.loading = 'lazy';
    const label = document.createElement('span');
    label.textContent = items[i].name;
    b.append(img, label);
    b.addEventListener('click', () => { closeModal(); go(i); });
    return b;
  }

  function render() {
    const p = items[index];
    nameEl.textContent = p.name;
    countEl.textContent = (index + 1) + ' of ' + items.length;
    if (p.book_url) { bookEl.href = p.book_url; bookEl.hidden = false; } else { bookEl.hidden = true; }
    prevBtn.disabled = index === 0;
    nextBtn.disabled = index === items.length - 1;
    sidePrev.hidden = page <= 1;
    sideNext.hidden = page >= pages;
    thumbs.replaceChildren();
    for (let i = (page - 1) * PER_PAGE; i < Math.min(page * PER_PAGE, items.length); i++) thumbs.appendChild(thumbButton(i));
  }

  function load() {
    pano.classList.remove('is-on');
    if (viewer) { try { viewer.destroy(); } catch (e) {} }
    viewer = pannellum.viewer('panorama', {
      type: 'equirectangular',
      panorama: items[index].image,
      autoLoad: true,
      compass: false,
      showControls: false,
      autoRotate: 5,
      autoRotateInactivityDelay: 5000,
    });
    viewer.on('load', () => pano.classList.add('is-on'));
  }

  function go(i) {
    index = Math.max(0, Math.min(items.length - 1, i));
    page = Math.floor(index / PER_PAGE) + 1;
    render();
    load();
  }

  function openModal() {
    grid.replaceChildren();
    for (let i = 0; i < items.length; i++) grid.appendChild(thumbButton(i));
    modal.hidden = false;
    document.getElementById('tv-close').focus();
  }
  function closeModal() { modal.hidden = true; }

  prevBtn.addEventListener('click', () => go(index - 1));
  nextBtn.addEventListener('click', () => go(index + 1));
  sidePrev.addEventListener('click', () => { page = Math.max(1, page - 1); render(); });
  sideNext.addEventListener('click', () => { page = Math.min(pages, page + 1); render(); });
  document.getElementById('tv-all').addEventListener('click', openModal);
  document.getElementById('tv-close').addEventListener('click', closeModal);
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeModal();
    if (!modal.hidden) return;
    if (e.key === 'ArrowRight') go(index + 1);
    if (e.key === 'ArrowLeft') go(index - 1);
  });

  render();
  load();
})();
