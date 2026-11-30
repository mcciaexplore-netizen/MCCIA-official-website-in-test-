// AI Studio: count-up numbers when they scroll into view. Without JS (or with reduced motion) the final numbers are already in the HTML.
(function () {
  var els = [].slice.call(document.querySelectorAll('[data-count]'));
  if (!els.length || !('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var fmt = function (n) { return n.toLocaleString('en-IN'); };
  function run(el) {
    var end = +el.dataset.count, suf = el.dataset.suffix || '', t0 = null, dur = 1400;
    function step(t) {
      if (t0 === null) t0 = t;
      var p = Math.min((t - t0) / dur, 1), e = 1 - Math.pow(1 - p, 3);
      el.textContent = fmt(Math.round(end * e)) + suf;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  var io = new IntersectionObserver(function (list) {
    list.forEach(function (x) { if (x.isIntersecting) { run(x.target); io.unobserve(x.target); } });
  }, { threshold: 0.4 });
  els.forEach(function (el) { el.textContent = '0' + (el.dataset.suffix || ''); io.observe(el); });
})();
