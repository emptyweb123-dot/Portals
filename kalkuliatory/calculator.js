document.addEventListener('DOMContentLoaded', () => {
  const form = document.querySelector('#electricity-calculator');
  if (!form) return;
  const fields = {
    power: form.elements.power,
    hours: form.elements.hours,
    days: form.elements.days,
    count: form.elements.count,
    tariff: form.elements.tariff,
  };
  const consumption = document.querySelector('#consumption');
  const cost = document.querySelector('#cost');
  const error = document.querySelector('#calc-error');
  const hint = document.querySelector('#cost-hint');
  const number = new Intl.NumberFormat('uk-UA', { maximumFractionDigits: 2 });

  function parse(input, { min = 0, max = Infinity, integer = false, optional = false } = {}) {
    const raw = input.value.trim().replace(/\s+/g, '');
    if (optional && raw === '') {
      input.removeAttribute('aria-invalid');
      return null;
    }
    const value = /^\d+(?:[.,]\d+)?$/.test(raw) ? Number(raw.replace(',', '.')) : NaN;
    const valid = Number.isFinite(value) && value >= min && value <= max && (!integer || Number.isInteger(value));
    input.setAttribute('aria-invalid', String(!valid));
    return valid ? value : NaN;
  }

  function update() {
    const power = parse(fields.power, { min: 0.01, max: 1000000 });
    const hours = parse(fields.hours, { min: 0, max: 24 });
    const days = parse(fields.days, { min: 1, max: 366, integer: true });
    const count = parse(fields.count, { min: 1, max: 10000, integer: true });
    const tariff = parse(fields.tariff, { min: 0, max: 100000, optional: true });
    if ([power, hours, days, count].some(Number.isNaN) || Number.isNaN(tariff)) {
      consumption.textContent = '—';
      cost.textContent = '—';
      error.textContent = 'Перевірте введені числа: години — від 0 до 24, дні — від 1 до 366, кількість приладів — ціле число.';
      error.hidden = false;
      hint.hidden = true;
      return;
    }
    error.hidden = true;
    const kwh = power * hours * days * count / 1000;
    consumption.textContent = number.format(kwh);
    cost.textContent = tariff === null ? '—' : number.format(kwh * tariff);
    hint.hidden = tariff !== null;
  }

  form.addEventListener('input', update);
  form.addEventListener('submit', event => event.preventDefault());
  update();
});
