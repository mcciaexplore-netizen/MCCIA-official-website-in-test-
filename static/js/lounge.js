// Members Lounge Booking: "By Location" heading collapses / expands the location list.
(function () {
  const btn = document.querySelector('.lg-toggle');
  const list = document.getElementById('lg-locs');
  if (!btn || !list) return;
  btn.addEventListener('click', () => {
    const open = btn.getAttribute('aria-expanded') !== 'true';
    btn.setAttribute('aria-expanded', open);
    list.hidden = !open;
    btn.classList.toggle('shut', !open);
  });
})();
