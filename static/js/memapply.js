(function () {
  var f = document.getElementById('ma-form'); if (!f) return;
  var steps = [].slice.call(f.querySelectorAll('.ma-step')), dots = f.querySelectorAll('.ma-steps li'), cur = 0;
  var GST = /^\d{2}[A-Z]{5}\d{4}[A-Z][A-Z\d]Z[A-Z\d]$/, PAN = /^[A-Z]{5}\d{4}[A-Z]$/;
  var val = function (n) { return (f.elements[n].value || '').trim(); };
  var radio = function (n) { return f.querySelector('[name=' + n + ']:checked').value; };
  function show(i) {
    cur = i; steps.forEach(function (s, k) { s.hidden = k !== i; });
    dots.forEach(function (d, k) { d.classList.toggle('on', k <= i); });
    window.scrollTo({ top: f.offsetTop - 90, behavior: 'smooth' });
  }
  function fail(step, msg, names) {
    step.querySelector('.ma-err').textContent = msg;
    (names || []).forEach(function (n) { f.elements[n].classList.add('bad'); });
    return false;
  }
  function check(i) {
    var s = steps[i]; s.querySelector('.ma-err').textContent = '';
    f.querySelectorAll('.bad').forEach(function (x) { x.classList.remove('bad'); });
    if (i === 0 && radio('previous_member') === 'yes') {
      if (!(val('previous_membership_no') || val('previous_udyam') || val('previous_pan'))) return fail(s, 'Please provide any one of the details.', ['previous_membership_no']);
      if (val('previous_pan') && !PAN.test(val('previous_pan').toUpperCase())) return fail(s, 'Please provide valid Pan Number.', ['previous_pan']);
    }
    if (i === 1 && radio('gst_applicable') === 'yes' && !GST.test(val('gst_no').toUpperCase())) return fail(s, 'Please Enter a valid GST Number.', ['gst_no']);
    if (i === 2) {
      var org = radio('applicant_type') === 'Organization';
      if (org && val('organisation').length < 2) return fail(s, 'Please enter valid Organization name.', ['organisation']);
      if (org && !val('contact_person')) return fail(s, 'Please enter the contact person name.', ['contact_person']);
      if (val('applicant_name').length < 3) return fail(s, 'Please provide your valid name.', ['applicant_name']);
      var d = val('mobile').replace(/\D/g, ''); if (d.length < 10 || d.length > 15) return fail(s, 'Please provide valid Mobile Number.', ['mobile']);
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(val('email'))) return fail(s, 'Please provide your valid Email ID.', ['email']);
    }
    return true;
  }
  f.addEventListener('change', function () {
    document.getElementById('ma-prev').hidden = radio('previous_member') !== 'yes';
    document.getElementById('ma-gst').hidden = radio('gst_applicable') !== 'yes';
    document.getElementById('ma-org').hidden = radio('applicant_type') !== 'Organization';
  });
  f.querySelectorAll('[data-next]').forEach(function (b) { b.addEventListener('click', function () { if (check(cur)) show(cur + 1); }); });
  f.querySelectorAll('[data-back]').forEach(function (b) { b.addEventListener('click', function () { show(cur - 1); }); });
  f.addEventListener('submit', function (e) {
    e.preventDefault(); if (!check(2)) return;
    var err = steps[2].querySelector('.ma-err');
    fetch(f.action, { method: 'POST', body: new FormData(f), headers: { 'X-Requested-With': 'XMLHttpRequest' } })
      .then(function (r) { return r.json().then(function (j) { return [r.ok, j]; }); })
      .then(function (a) {
        if (a[0]) { steps.forEach(function (s) { s.hidden = true; }); var d = document.getElementById('ma-done'); d.querySelector('p').textContent = a[1].message; d.hidden = false; dots.forEach(function (x) { x.classList.add('on'); }); return; }
        err.textContent = Object.values(a[1].errors).join(' ');
      }).catch(function () { err.textContent = 'Could not send. Please try again.'; });
  });
})();
