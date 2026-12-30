// Fills the Nea Attiki Odos e-PASS form. Never submits, never writes the ID number or the tax number.
// Each entry is [field number, text its label must contain].
var EPASS_FORMS = {
  private: {
    form: 9, id: 18, afm: 19, locker: 107,
    firstName: [6, 'Όνομα'], lastName: [7, 'Επώνυμο'], fatherName: [8, 'Πατρώνυμο'],
    job: [21, 'Επάγγελμα'], country: [41, 'Χώρα'], region: [42, 'Νομός'], city: [39, 'Πόλη'], zip: [40, 'Τ.Κ'],
    street: [23, 'Οδός'], number: [38, 'Αριθμός'], phone: [43, 'Τηλέφωνο'], mobile: [44, 'Κινητό'], email: [45, 'Email'],
    plate: [76, 'κυκλοφορίας'], category: [77, 'Κατηγορία'], delivery: [104, 'αποστολής'],
    ship: { country: [91, 'Χώρα'], region: [92, 'Νομός'], city: [88, 'Πόλη'], zip: [89, 'ΤΚ'], street: [85, 'Οδός'], number: [86, 'Αριθμός'], email: [99, 'Email'] },
  },
  freelancer: {
    form: 10, id: 8, afm: 9, locker: 56,
    firstName: [4, 'Όνομα'], lastName: [5, 'Επώνυμο'], fatherName: [6, 'Πατρώνυμο'],
    job: [11, 'Επάγγελμα'], country: [18, 'Χώρα'], region: [19, 'Νομός'], city: [16, 'Πόλη'], zip: [17, 'Τ.Κ'],
    street: [13, 'Οδός'], number: [14, 'Αριθμός'], phone: [20, 'Τηλέφωνο'], mobile: [21, 'Κινητό'], email: [22, 'Email'],
    plate: [29, 'κυκλοφορίας'], category: [30, 'Κατηγορία'], delivery: [53, 'αποστολής'],
    ship: { country: [41, 'Χώρα'], region: [42, 'Νομός'], city: [39, 'Πόλη'], zip: [40, 'ΤΚ'], street: [37, 'Οδός'], number: [38, 'Αριθμός'], email: [47, 'Email'] },
  },
  company: {
    form: 11, id: 10, afm: 11, locker: 57,
    company: [4, 'Επωνυμία'], representative: [5, 'Εκπρόσωπος'], contact: [7, 'Επικοινωνίας'],
    job: [13, 'Επάγγελμα'], country: [19, 'Χώρα'], region: [20, 'Νομός'], city: [17, 'Πόλη'], zip: [18, 'Τ.Κ'],
    street: [15, 'Οδός'], number: [16, 'Αριθμός'], phone: [21, 'Τηλέφωνο'], mobile: [22, 'Κινητό'], email: [47, 'Email'],
    plate: [30, 'κυκλοφορίας'], category: [31, 'Κατηγορία'], delivery: [54, 'αποστολής'],
    ship: { country: [42, 'Χώρα'], region: [43, 'Νομός'], city: [40, 'Πόλη'], zip: [41, 'ΤΚ'], street: [38, 'Οδός'], number: [39, 'Αριθμός'], email: [49, 'Email'] },
  },
};
var epassWait = ms => new Promise(r => setTimeout(r, ms));
var epassPlain = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/\s+/g, ' ').trim().toUpperCase();
var epassLabel = box => ((box.querySelector('legend, .gfield_label') || {}).textContent || '').replace(/\s+/g, ' ').trim();

// The lists start with «Επιλέξτε ...», which has a value but is not an answer.
var epassFilled = el => Boolean(el && el.value) && !(el.tagName === 'SELECT' && /^ΕΠΙΛΕΞΤΕ/.test(epassPlain(el.selectedOptions[0].text)));

// Some name fields wrap their input in a div that carries the field's own id, so look inside the field.
var epassInput = box => {
  const all = [...box.querySelectorAll('input:not([type=hidden]):not([type=file]), select, textarea')];
  return all.find(e => e.offsetParent) || all[0];
};

async function epassFill(data) {
  const map = EPASS_FORMS[data.type];
  if (!map) return 'type must be private, freelancer or company';
  // The freelancer and company forms load after their tab is clicked.
  for (let i = 0; i < 20 && !document.getElementById(`gform_${map.form}`); i++) await epassWait(500);
  if (!document.getElementById(`gform_${map.form}`)) return 'form not found, click its tab first';
  await epassWait(1000);
  const out = [], written = [];

  async function put(name, [n, expected], value) {
    if (value === undefined || value === null || value === '') {
      if (name !== 'mobile') out.push(`${name}: MISSING`);
      return;
    }
    const box = document.getElementById(`field_${map.form}_${n}`);
    if (!box || !epassPlain(epassLabel(box)).includes(epassPlain(expected))) {
      out.push(`${name}: CHANGED, expected "${expected}", page has "${box ? epassLabel(box) : 'nothing'}"`);
      return;
    }
    const radios = [...box.querySelectorAll('input[type=radio]')];
    if (radios.length) {
      const text = r => epassPlain((box.querySelector(`label[for="${r.id}"]`) || {}).textContent || '').replace(/ /g, '');
      const wanted = epassPlain(value).replace(/ /g, '');
      const hit = radios.find(r => text(r).startsWith(wanted));
      if (!hit) { out.push(`${name}: NO OPTION for "${value}"`); return; }
      if (!hit.checked) hit.click();
      await epassWait(300);
      out.push(`${name}: ${hit.checked ? 'ok' : 'NOT SET'}`);
      return;
    }
    const el = epassInput(box);
    if (!el) { out.push(`${name}: CHANGED, no input`); return; }
    let next = String(value);
    if (el.tagName === 'SELECT') {
      const options = [...el.options].filter(o => o.value);
      const wanted = epassPlain(value);
      const hit = options.find(o => epassPlain(o.text) === wanted);
      if (!hit) {
        const near = options.filter(o => epassPlain(o.text).includes(wanted.slice(0, 5))).slice(0, 8).map(o => o.text.trim());
        out.push(`${name}: NO OPTION for "${value}"${near.length ? ', close: ' + near.join(' | ') : ''}`);
        return;
      }
      next = hit.value;
    }
    el.focus();
    el.value = next;
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
    el.blur();
    if (el.tagName === 'SELECT') await epassWait(400);
    written.push({ name, el });
    out.push(`${name}: ${epassFilled(el) ? 'ok' : 'NOT SET'}`);
  }

  const values = { country: 'Greece', ...data };
  for (const name of Object.keys(map)) {
    if (['form', 'id', 'afm', 'locker', 'ship'].includes(name)) continue;
    await put(name, map[name], values[name]);
  }
  if (epassPlain(data.delivery || '') === 'COURIER') {
    const contact = { country: values.country, region: data.region, city: data.city, zip: data.zip, street: data.street, number: data.number, email: data.email };
    const ship = { ...contact, ...(data.ship || {}) };
    for (const name of Object.keys(map.ship)) await put(`ship.${name}`, map.ship[name], ship[name]);
  }
  await epassWait(1000);
  for (const w of written) {
    if (!epassFilled(w.el)) out.push(`${w.name}: EMPTY after filling, do it by hand`);
  }
  return out.join('\n');
}

function epassStatus(type) {
  const map = EPASS_FORMS[type];
  if (!map) return 'type must be private, freelancer or company';
  const boxes = [...document.querySelectorAll(`#gform_${map.form} .gfield_contains_required`)].filter(b => b.offsetParent);
  const empty = [], files = [];
  for (const box of boxes) {
    const label = epassLabel(box).slice(0, 70);
    const radios = box.querySelectorAll('input[type=radio]');
    const file = box.querySelector('input[type=file]');
    const uploaded = [...box.querySelectorAll('.ginput_preview')].map(p => p.textContent.replace(/\s+/g, ' ').trim());
    if (file || box.querySelector('.gform_drop_area')) {
      const names = uploaded.length ? uploaded : [...((file && file.files) || [])].map(f => f.name);
      if (names.length) files.push(`${label}: ${names.join(', ')}`); else empty.push(label);
    } else if (radios.length) {
      if (![...radios].some(r => r.checked)) empty.push(label);
    } else {
      const el = epassInput(box);
      if (!epassFilled(el)) empty.push(label);
    }
  }
  const delivery = document.querySelector(`#field_${map.form}_${map.delivery[0]} input:checked`);
  const locker = document.getElementById(`input_${map.form}_${map.locker}`);
  if (delivery && /box\s*now/i.test(delivery.parentElement.textContent) && !(locker && locker.value)) empty.push('BOX NOW locker, not chosen yet');
  return `Visible required fields: ${boxes.length}\nStill empty:\n${empty.join('\n') || 'none'}\nFiles:\n${files.join('\n') || 'none'}`;
}
