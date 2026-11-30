/* MCCIA Awards nomination form: capital-letter fields, validation messages, AJAX submit. */
(function () {
  var f = document.getElementById('aw-form');
  if (!f) return;
  var msg = document.getElementById('aw-msg'), btn = f.querySelector('button[type=submit]');
  f.querySelectorAll('[data-upper]').forEach(function (i) {
    i.addEventListener('input', function () { var s = i.selectionStart; i.value = i.value.toUpperCase(); try { i.setSelectionRange(s, s); } catch (e) {} });
  });
  function clear() {
    f.querySelectorAll('.aw-err').forEach(function (e) { e.textContent = ''; });
    f.querySelectorAll('.bad').forEach(function (e) { e.classList.remove('bad'); });
    msg.textContent = ''; msg.className = 'aw-msg';
  }
  function showErrors(errs) {
    var first = null;
    Object.keys(errs).forEach(function (n) {
      var slot = f.querySelector('.aw-err[data-for="' + n.replace(/"/g, '') + '"]');
      if (slot) { slot.textContent = errs[n]; if (!first) first = slot; }
      var inp = f.elements[n]; if (inp && inp.classList) inp.classList.add('bad');
    });
    if (first) first.parentElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }
  f.addEventListener('submit', function (e) {
    e.preventDefault(); clear();
    var local = {};
    f.querySelectorAll('[required]').forEach(function (i) {
      if (i.type === 'file' ? !i.files.length : !String(i.value).trim()) local[i.name] = 'This field is required.';
    });
    if (Object.keys(local).length) { showErrors(local); msg.className = 'aw-msg bad'; msg.textContent = 'Please complete the highlighted fields.'; return; }
    btn.disabled = true; btn.textContent = 'Submitting...';
    fetch(window.location.pathname, { method: 'POST', body: new FormData(f), headers: { 'X-Requested-With': 'XMLHttpRequest' } })
      .then(function (r) { return r.json().then(function (j) { return [r.ok, j]; }); })
      .then(function (a) {
        if (a[0]) {
          f.innerHTML = '<div class="aw-done"><h2>Nomination received</h2><p>' + a[1].message + '</p><a class="aw-btn" href="/awards/">Back to all awards</a></div>';
          window.scrollTo({ top: 0, behavior: 'smooth' });
        } else {
          showErrors(a[1].errors || {}); msg.className = 'aw-msg bad'; msg.textContent = 'Please correct the highlighted fields.';
        }
      })
      .catch(function () { msg.className = 'aw-msg bad'; msg.textContent = 'Could not submit. Please try again.'; })
      .finally(function () { btn.disabled = false; btn.textContent = 'Submit Nomination'; });
  });
})();
