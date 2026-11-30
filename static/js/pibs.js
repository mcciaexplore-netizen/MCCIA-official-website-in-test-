/* PIBS page: photo carousel (buttons, dots, swipe, auto-advance) and sponsor dialogs. */
(function () {
  var car = document.getElementById('pb-car');
  if (car) {
    var track = car.querySelector('.pb-track'), slides = track.children, dots = car.querySelectorAll('.pb-dots button'), i = 0, timer;
    function show(n) {
      i = (n + slides.length) % slides.length;
      track.style.transform = 'translateX(' + (-100 * i) + '%)';
      dots.forEach(function (d, k) { d.setAttribute('aria-selected', k === i ? 'true' : 'false'); });
    }
    function play() {
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      stop(); timer = setInterval(function () { show(i + 1); }, 5000);
    }
    function stop() { clearInterval(timer); }
    car.querySelector('.pb-prev').addEventListener('click', function () { show(i - 1); play(); });
    car.querySelector('.pb-next').addEventListener('click', function () { show(i + 1); play(); });
    dots.forEach(function (d, k) { d.addEventListener('click', function () { show(k); play(); }); });
    car.addEventListener('mouseenter', stop); car.addEventListener('mouseleave', play);
    car.addEventListener('focusin', stop); car.addEventListener('focusout', play);
    var x0 = null;
    car.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; stop(); }, { passive: true });
    car.addEventListener('touchend', function (e) {
      if (x0 !== null) { var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1)); }
      x0 = null; play();
    });
    show(0); play();
  }
  document.querySelectorAll('[data-open]').forEach(function (b) {
    b.addEventListener('click', function () {
      var d = document.getElementById(b.dataset.open);
      if (d && d.showModal) d.showModal();
    });
  });
  document.querySelectorAll('dialog.pb-dialog').forEach(function (d) {
    d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
  });
})();
