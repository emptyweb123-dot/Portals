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
