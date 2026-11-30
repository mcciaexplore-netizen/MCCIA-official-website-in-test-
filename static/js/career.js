(function () {
  var $ = function (s) { return document.querySelector(s); };
  var jobs = [].slice.call(document.querySelectorAll('.cr-job'));
  var q = $('#cr-q'), loc = $('#cr-loc'), type = $('#cr-type'), exp = $('#cr-exp');
  function apply() {
    var t = q.value.trim().toLowerCase(), r = exp.value ? exp.value.split('-').map(Number) : null, n = 0;
    jobs.forEach(function (j) {
      var ok = (!t || j.dataset.text.indexOf(t) > -1) && (!loc.value || j.dataset.loc === loc.value) && (!type.value || j.dataset.type === type.value);
      if (ok && r) ok = +j.dataset.min <= r[1] && Math.max(+j.dataset.max, +j.dataset.min) >= r[0];
      j.hidden = !ok; if (ok) n++;
    });
    $('#cr-count').textContent = n + (n === 1 ? ' position' : ' positions');
    $('#cr-empty').hidden = n > 0;
  }
  [q, loc, type, exp].forEach(function (e) { e.addEventListener('input', apply); });
  $('#cr-reset').addEventListener('click', function () { setTimeout(apply, 0); });
  apply();

  document.addEventListener('click', function (e) {
    var job = e.target.closest('.cr-job');
    if (e.target.classList.contains('cr-more') && job) {
      var o = job.classList.toggle('is-open'); e.target.setAttribute('aria-expanded', o);
      e.target.textContent = o ? 'Show Less' : 'More Details';
    }
    if (e.target.classList.contains('cr-apply') && job) openForm(job);
  });
  var dlg = $('#cr-dlg'), form = $('#cr-form'), msg = $('#cr-msg');
  function openForm(job) {
    form.reset(); msg.textContent = ''; msg.className = 'cr-msg';
    form.opening.value = job.dataset.id; $('#cr-for').textContent = job.querySelector('h3').textContent;
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
  }
  $('#cr-cancel').addEventListener('click', function () { dlg.close(); });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    fetch(form.dataset.url, { method: 'POST', body: new FormData(form), headers: { 'X-Requested-With': 'fetch' } })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (d.ok) { msg.className = 'cr-msg ok'; msg.textContent = d.message; form.querySelectorAll('input:not([type=hidden]),textarea').forEach(function (i) { i.value = ''; }); setTimeout(function () { dlg.close(); }, 2200); }
        else { msg.className = 'cr-msg err'; msg.textContent = Object.keys(d.errors).map(function (k) { return d.errors[k]; }).join(' '); }
      }).catch(function () { msg.className = 'cr-msg err'; msg.textContent = 'Something went wrong. Please try again.'; });
  });
})();
