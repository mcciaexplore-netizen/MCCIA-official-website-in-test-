// Book a Hall: listing filter (hall_landing) and booking page (hall_booking: 360 view, rental, charges).
(function () {
  // ---- listing ----
  const grid = document.getElementById('hl-grid');
  if (grid) {
    const cards = [...grid.querySelectorAll('.hl-card')];
    const empty = document.getElementById('hl-empty');
    const val = (n) => document.querySelector('input[name="' + n + '"]:checked').value;
    const apply = () => {
      const loc = val('loc'), type = val('type');
      let n = 0;
      cards.forEach((c) => {
        const show = c.dataset.loc === loc && (!type || c.dataset.type === type);
        c.hidden = !show; if (show) n++;
      });
      empty.hidden = n > 0;
      // keep the address in step with the live site's filter links
      const locIds = { 'S.B. Road': 1, 'Tilak Road': 2, 'Bhosari': 3, 'Hadapsar': 4, 'Ahilyanagar': 6 };
      const seat = ['', 'Theatre', 'Class Room', 'Board Room'].indexOf(type);
      history.replaceState(null, '', '?location_id=' + locIds[loc] + '&seating_style_id=' + seat);
    };
    document.querySelectorAll('.hl-filter input').forEach((i) => i.addEventListener('change', apply));
    apply();
    // warm the browser cache so the 360 view opens instantly
    const warmed = new Set();
    grid.addEventListener('pointerover', (e) => {
      const a = e.target.closest('.hl-book'); if (!a || warmed.has(a.href)) return; warmed.add(a.href);
      const l = document.createElement('link'); l.rel = 'prefetch'; l.href = a.href; document.head.appendChild(l);
    });
  }

  // ---- hall page ----
  const dataEl = document.getElementById('hall-data');
  if (!dataEl) return;
  const hall = JSON.parse(dataEl.textContent);
  const num = (s) => parseInt(String(s).replace(/,/g, ''), 10) || 0;
  const inr = (n) => Math.round(n).toLocaleString('en-IN');
  const m = hall.member.map(num), nm = hall.non_member.map(num);

  const pano = document.getElementById('hb-pano');
  if (pano && pano.dataset.src && window.pannellum) {
    pannellum.viewer('hb-pano', { type: 'equirectangular', panorama: pano.dataset.src, preview: pano.dataset.preview, autoLoad: true, autoRotate: 3, autoRotateInactivityDelay: 3000,
      showFullscreenCtrl: true, showZoomCtrl: true, compass: false, hfov: 105 });
  }

  // ---- date / time slots (several dates can be added) ----
  const rowsEl = document.getElementById('hp-rows'), msg = document.getElementById('hb-msg');
  const out = document.getElementById('hb-rows'), cont = document.getElementById('hb-continue');
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const iso = (d) => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  const minDate = iso(new Date(today.getTime() + 86400000));
  const pad = (n) => String(n).padStart(2, '0');
  const opts = (list, sel) => list.map((v) => '<option' + (v === sel ? ' selected' : '') + '>' + v + '</option>').join('');
  const HRS = Array.from({ length: 12 }, (_, i) => pad(i + 1)), MINS = ['00', '15', '30', '45'], AP = ['AM', 'PM'];
  const timeSel = (n, h, a) => '<div class="grp"><select data-k="' + n + 'h" aria-label="' + n + ' hour">' + opts(HRS, h) + '</select><select data-k="' + n + 'm" aria-label="' + n + ' minutes">' + opts(MINS, '00') + '</select><select data-k="' + n + 'a" aria-label="' + n + ' AM/PM">' + opts(AP, a) + '</select></div>';
  function addRow() {
    const r = document.createElement('div'); r.className = 'hp-row';
    r.innerHTML = '<label class="hp-f"><span>Booking Date</span><input type="date" data-k="d" min="' + minDate + '"></label>'
      + '<div class="hp-f"><span>From</span>' + timeSel('f', '10', 'AM') + '</div><div class="hp-f"><span>To</span>' + timeSel('t', '12', 'PM') + '</div>'
      + '<button type="button" class="hp-del" aria-label="Remove this date">&times;</button>';
    rowsEl.appendChild(r);
  }
  const to24 = (h, m, a) => ((+h % 12) + (a === 'PM' ? 12 : 0)) * 60 + +m;
  const fail = (t) => { msg.textContent = t; msg.className = 'hb-msg err'; };
  const blank = () => {
    out.innerHTML = '<tr><td>' + hall.name + '</td><td>&#8377;</td><td>&#8377;</td></tr><tr class="hp-sub"><td>GST/IGST ( 18% )</td><td>&#8377;</td><td>&#8377;</td></tr><tr class="hp-sub"><td>Total payable amount</td><td>&#8377;</td><td>&#8377;</td></tr>';
    cont.disabled = true;
  };
  // price for h hours from [2h, 4h, 8h, extra]
  function price(r, h) {
    const extra = r[3], best = [];
    for (const [t, p] of [[2, r[0]], [4, r[1]], [8, r[2]]]) best.push(h <= t ? p : p + Math.ceil(h - t) * extra);
    return Math.min(...best);
  }
  function recalc() {
    const items = []; let incomplete = false, error = '';
    rowsEl.querySelectorAll('.hp-row').forEach((r) => {
      const v = (k) => r.querySelector('[data-k="' + k + '"]').value;
      if (!v('d')) { incomplete = true; return; }
      const d = new Date(v('d') + 'T00:00:00');
      if (d <= today) { error = 'Online bookings must be made at least one day ahead.'; return; }
      const a = to24(v('fh'), v('fm'), v('fa')), b = to24(v('th'), v('tm'), v('ta'));
      if (b <= a) { error = '"To" time must be after "From" time.'; return; }
      if (a < 480 || b > 1260) { error = 'Halls can be booked between 8:00 AM and 9:00 PM.'; return; }
      items.push({ d, hours: (b - a) / 60 });
    });
    msg.textContent = ''; msg.className = 'hb-msg';
    if (error) { fail(error); return blank(); }
    if (!items.length) { if (incomplete) msg.textContent = 'Select a booking date to see the charges.'; return blank(); }
    let tm = 0, tn = 0, html = '';
    items.forEach((i) => {
      const wk = i.d.getDay() === 0 || i.d.getDay() === 6, f = wk ? 1.25 : 1;
      const pm = price(m, i.hours) * f, pn = price(nm, i.hours) * f; tm += pm; tn += pn;
      html += '<tr><td>' + hall.name + ' &ndash; ' + i.d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) + ' (' + i.hours + ' hr' + (i.hours === 1 ? '' : 's') + (wk ? ', weekend +25%' : '') + ')</td><td>&#8377; ' + inr(pm) + '</td><td>&#8377; ' + inr(pn) + '</td></tr>';
    });
    html += '<tr class="hp-sub"><td>GST/IGST ( 18% )</td><td>&#8377; ' + inr(tm * .18) + '</td><td>&#8377; ' + inr(tn * .18) + '</td></tr>'
      + '<tr class="hp-sub"><td>Total payable amount</td><td>&#8377; ' + inr(tm * 1.18) + '</td><td>&#8377; ' + inr(tn * 1.18) + '</td></tr>';
    out.innerHTML = html; cont.disabled = incomplete;
  }
  rowsEl.addEventListener('input', recalc);
  rowsEl.addEventListener('click', (e) => {
    if (!e.target.classList.contains('hp-del')) return;
    if (rowsEl.children.length > 1) e.target.closest('.hp-row').remove(); else e.target.closest('.hp-row').querySelector('[data-k="d"]').value = '';
    recalc();
  });
  document.getElementById('hp-add').addEventListener('click', () => { addRow(); recalc(); });
  cont.addEventListener('click', () => {
    msg.textContent = 'Booking details noted for ' + hall.name + '. Online confirmation is not connected yet; please contact the hall coordinator.';
    msg.className = 'hb-msg';
  });
  try { addRow(); blank(); } catch (e) { msg.textContent = 'Could not load the date picker. Please refresh the page.'; }
})();
