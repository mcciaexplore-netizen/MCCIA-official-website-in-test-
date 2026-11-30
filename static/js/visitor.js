// Visitor check-in (front end only): four steps, validated in the browser. Nothing is sent or stored.
(function () {
  var form = document.getElementById('vs-form');
  if (!form) return;
  var steps = form.querySelectorAll('.vs-step');
  var dots = document.querySelectorAll('[data-dot]');
  var current = 1;

  function show(n) {
    current = n;
    steps.forEach(function (s) { s.classList.toggle('on', +s.dataset.step === n); });
    dots.forEach(function (d) { d.classList.toggle('on', +d.dataset.dot <= Math.min(n, 3)); });
    document.querySelector('.vs-steps').hidden = n === 4;
    var focus = form.querySelector('.vs-step.on input, .vs-step.on select, .vs-step.on button');
    if (focus) focus.focus();
  }
  function check(step) {
    var err = step.querySelector('.vs-err');
    var pane = step.querySelector('.vs-pane:not([hidden])');
    var scope = pane || step;
    var bad = null;
    scope.querySelectorAll('[required]').forEach(function (f) { if (!bad && !f.value.trim()) bad = f; });
    ['email', 'email2'].forEach(function (n) {
      var f = scope.querySelector('[name=' + n + ']');
      if (!bad && f && f.value && !f.checkValidity()) bad = f;
    });
    if (err) { err.hidden = !bad; err.textContent = bad ? 'Please complete the highlighted field.' : ''; }
    form.querySelectorAll('.bad').forEach(function (f) { f.classList.remove('bad'); });
    if (bad) { bad.classList.add('bad'); bad.focus(); }
    return !bad;
  }
  function summary() {
    var f = form.elements;
    form.querySelector('[data-summary]').textContent =
      'Visiting ' + (f.whom.value || '-') + ' at ' + (f.branch.value || '-');
  }
  function method(m) {
    form.querySelectorAll('[data-method]').forEach(function (b) { b.setAttribute('aria-selected', b.dataset.method === m); });
    form.querySelectorAll('[data-pane]').forEach(function (p) { p.hidden = p.dataset.pane !== m; });
  }

  form.addEventListener('click', function (e) {
    var t = e.target.closest('button, a');
    if (!t) return;
    if (t.hasAttribute('data-next')) {
      var step = t.closest('.vs-step');
      if (!check(step)) return;
      if (current === 2) { summary(); method(form.elements.method.value === 'aadhaar' ? 'aadhaar' : 'manual'); }
      show(current + 1);
    } else if (t.hasAttribute('data-back')) { show(current - 1); }
    else if (t.hasAttribute('data-method')) { method(t.dataset.method); }
    else if (t.hasAttribute('data-method-link')) { e.preventDefault(); method('manual'); }
    else if (t.hasAttribute('data-reset')) { form.reset(); method('manual'); show(1); }
  });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!check(form.querySelector('.vs-step.on'))) return;
    var f = form.elements;
    form.querySelector('[data-out=name]').textContent = f.fullname.value;
    form.querySelector('[data-out=visit]').textContent = f.whom.value + ' - ' + f.branch.value;
    form.querySelector('[data-out=time]').textContent = new Date().toLocaleString();
    show(4);
  });
})();
