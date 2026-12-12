/* Shared arithmetic for the lightweight, client-side calculators. */
(function (root) {
  const core = {
    percentOf(value, percent) { return value * percent / 100; },
    percentRatio(part, whole) { return part / whole * 100; },
    percentChange(before, after) { return (after - before) / before * 100; },
    vatAdd(net, rate) { const tax = net * rate / 100; return { net, tax, gross: net + tax }; },
    vatExtract(gross, rate) { const net = gross / (1 + rate / 100); return { net, tax: gross - net, gross }; },
    discount(price, rate) { const saving = price * rate / 100; return { saving, final: price - saving }; },
    fuel(distance, litersPer100Km, pricePerLiter) { const liters = distance * litersPer100Km / 100; return { liters, cost: liters * pricePerLiter }; },
    bmi(weightKg, heightCm) { return weightKg / ((heightCm / 100) ** 2); },
    dateDifference(start, end) { return Math.abs((end - start) / 86400000); },
    dateAdd(start, days) { return new Date(start.getTime() + days * 86400000); },
  };
  root.MurchoCalc = core;
  if (typeof module !== 'undefined' && module.exports) module.exports = core;
  if (typeof document === 'undefined') return;

  const number = new Intl.NumberFormat('uk-UA', { maximumFractionDigits: 2 });
  const oneDecimal = new Intl.NumberFormat('uk-UA', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const longDate = new Intl.DateTimeFormat('uk-UA', { dateStyle: 'long', timeZone: 'UTC' });

  function readNumber(input) {
    const raw = input.value.trim().replace(/\s+/g, '');
    const value = /^-?\d+(?:[.,]\d+)?$/.test(raw) ? Number(raw.replace(',', '.')) : NaN;
    const min = Number(input.dataset.min ?? 0);
    const max = Number(input.dataset.max ?? 1000000000);
    const valid = Number.isFinite(value) && value >= min && value <= max && (input.dataset.integer !== 'true' || Number.isInteger(value));
    input.setAttribute('aria-invalid', String(!valid));
    return valid ? value : NaN;
  }

  function readDate(input) {
    const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(input.value);
    if (!match) { input.setAttribute('aria-invalid', 'true'); return null; }
    const year = Number(match[1]), month = Number(match[2]), day = Number(match[3]);
    const date = new Date(Date.UTC(year, month - 1, day));
    const valid = date.getUTCFullYear() === year && date.getUTCMonth() === month - 1 && date.getUTCDate() === day;
    input.setAttribute('aria-invalid', String(!valid));
    return valid ? date : null;
  }

  function compute(form) {
    const type = form.dataset.calc;
    const inputs = [...form.querySelectorAll('input')];
    const values = inputs.map(input => input.type === 'date' ? readDate(input) : readNumber(input));
    const output = form.querySelector('.calculator-output');
    const error = output.querySelector('.calculator-error');
    const invalid = values.some(value => value === null || Number.isNaN(value));
    if (!error.dataset.original) error.dataset.original = error.textContent;
    error.textContent = error.dataset.original;
    error.hidden = !invalid;
    const result = output.querySelectorAll('[data-result]');
    if (invalid) { result.forEach(node => { node.textContent = '—'; }); return; }
    const [a, b, c] = values;
    const set = (name, value, format = number) => {
      const node = output.querySelector(`[data-result="${name}"]`);
      if (node) node.textContent = typeof value === 'string' ? value : format.format(value);
    };
    if (type === 'percent-of') set('result', core.percentOf(a, b));
    if (type === 'percent-ratio') {
      if (b === 0) { error.hidden = false; result.forEach(node => { node.textContent = '—'; }); return; }
      set('result', core.percentRatio(a, b));
    }
    if (type === 'percent-change') {
      if (a === 0) { error.hidden = false; result.forEach(node => { node.textContent = '—'; }); return; }
      const change = core.percentChange(a, b);
      set('result', (change > 0 ? '+' : '') + number.format(change));
    }
    if (type === 'vat-add' || type === 'vat-extract') {
      const data = type === 'vat-add' ? core.vatAdd(a, b) : core.vatExtract(a, b);
      set('net', data.net); set('tax', data.tax); set('gross', data.gross);
    }
    if (type === 'discount') {
      const data = core.discount(a, b); set('saving', data.saving); set('final', data.final);
    }
    if (type === 'fuel') {
      const data = core.fuel(a, b, c); set('liters', data.liters); set('cost', data.cost);
    }
    if (type === 'bmi') set('result', core.bmi(a, b), oneDecimal);
    const money = value => Math.round(value * 100);
    const fail = message => {
      error.textContent = message;
      error.hidden = false;
      result.forEach(node => { node.textContent = '—'; });
    };
    const [,,, d, e, f] = values;
    if (type === 'vik-kota') {
      const age = a + b / 12;
      set('out0', age <= 1 ? 15 * age : age <= 2 ? 15 + 9 * (age - 1) : 24 + 4 * (age - 2));
      set('out1', age < 1 ? 'Стажер із бешкетів' : age < 3 ? 'Інспектор коробок' : age < 8 ? 'Директор дивана' : 'Професор дрімоти');
    }
    if (type === 'chas-u-telefoni') {
      if (a === 24 && b) return fail('У добі лише 24 години. Зменште час.');
      const hours = (60 * a + b) * 365 / 60;
      set('out0', hours); set('out1', hours / 24); set('out2', Math.floor(hours / 2));
    }
    if (type === 'pitsa') {
      const area = diameter => Math.PI * (diameter / 2) ** 2;
      const first = money(100 * b / area(a)), second = money(100 * e / area(d));
      set('out0', first / 100); set('out1', second / 100);
      set('out2', first === second ? 'Однаково' : first < second ? 'А' : 'Б');
      set('out3', area(a) * c); set('out4', area(d) * f);
    }
    if (type === 'rakhunok') {
      const tip = Math.round(money(a) * b / 100);
      const total = money(a) + tip;
      set('out0', total / c / 100); set('out1', tip / 100); set('out2', total / 100);
    }
    if (type === 'zaoshchadzhennia') {
      const remaining = Math.max(0, money(a) - money(b));
      const months = Math.ceil(remaining / money(c));
      set('out0', months); set('out1', remaining / 100);
      set('out2', months ? (remaining - (months - 1) * money(c)) / 100 : 0);
    }
    if (type === 'farba') {
      const walls = a * b - c;
      if (walls <= 0) return fail('Площа вікон і дверей має бути меншою за площу всіх стін.');
      const liters = walls * d / e * 1.1;
      set('out0', walls); set('out1', liters); set('out2', Math.ceil(Number((liters / f).toPrecision(14))));
    }
    if (type === 'date-diff') set('result', core.dateDifference(a, b));
    if (type === 'date-add') set('result', longDate.format(core.dateAdd(a, b)));
  }

  document.addEventListener('DOMContentLoaded', () => {
    for (const form of document.querySelectorAll('form[data-calc]')) {
      const dateInputs = [...form.querySelectorAll('input[type="date"]')];
      if (dateInputs.length) {
        const now = new Date();
        const today = new Date(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()));
        dateInputs.forEach((input, index) => {
          if (!input.value) input.value = new Date(today.getTime() + index * 86400000).toISOString().slice(0, 10);
        });
      }
      form.addEventListener('input', () => compute(form));
      form.addEventListener('change', () => compute(form));
      form.addEventListener('submit', event => event.preventDefault());
      compute(form);
    }
  });
})(typeof window !== 'undefined' ? window : globalThis);
