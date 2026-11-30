/* Expo pages: testimonial slider (prev / next, swipe, counter). */
(function () {
  var box = document.getElementById('ex-ts');
  if (!box) return;
  var track = box.querySelector('.ex-ttrack'), n = track.children.length, i = 0, count = box.querySelector('.ex-tcount');
  function show(k) {
    i = (k + n) % n;
    track.style.transform = 'translateX(' + (-100 * i) + '%)';
    count.textContent = (i + 1) + ' / ' + n;
  }
  box.querySelector('.ex-tprev').addEventListener('click', function () { show(i - 1); });
  box.querySelector('.ex-tnext').addEventListener('click', function () { show(i + 1); });
  var x0 = null;
  box.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  box.addEventListener('touchend', function (e) {
    if (x0 !== null) { var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1)); }
    x0 = null;
  });
  show(0);
})();
