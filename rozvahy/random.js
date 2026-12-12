(() => {
  const form = document.querySelector('#draw');
  const out = form.querySelector('output');
  const note = form.querySelector('[role=status]');
  const button = form.querySelector('button');
  const original = button.textContent;
  const buf = new Uint32Array(1);
  function pick(n) {
    const limit = 2 ** 32 - (2 ** 32 % n);
    do { crypto.getRandomValues(buf); } while (buf[0] >= limit);
    return buf[0] % n;
  }
  let queue = [];
  let round = 0;
  form.addEventListener('input', () => {
    queue = [];
    round = 0;
    out.textContent = '?';
    note.textContent = '';
    button.textContent = original;
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const data = new FormData(form);
    const fail = msg => { note.textContent = msg; out.textContent = '?'; };
    if (data.has('low')) {
      const [low, high, count] = ['low','high','count'].map(k => {
        const raw = data.get(k).trim();
        return /^-?\d+$/.test(raw) ? Number(raw) : NaN;
      });
      if (![low,high,count].every(Number.isInteger) || low < -1e9 || high > 1e9 || low > high)
        return fail('Введіть цілі межі від −1 млрд до 1 млрд. Перша має бути не більшою за другу.');
      if (count < 1 || count > 50) return fail('Оберіть від 1 до 50 чисел.');
      const size = high - low + 1;
      if (data.has('unique') && count > size) return fail('Для такої кількості різних чисел розширте діапазон.');
      const values = [];
      while (values.length < count) {
        const value = low + pick(size);
        if (!data.has('unique') || !values.includes(value)) values.push(value);
      }
      out.textContent = values.join(' · ');
    } else if (data.has('names')) {
      if (!queue.length) {
        const names = data.get('names').split(/[\n,]+/).map(s => s.trim()).filter(Boolean);
        if (names.length < 2 || names.length > 100) return fail('Введіть від 2 до 100 імен.');
        if (new Set(names.map(s => s.toLocaleLowerCase('uk'))).size !== names.length)
          return fail('Імена повторюються. Додайте ініціали, щоб розрізнити гравців.');
        queue = names;
        round = 0;
      }
      out.textContent = queue.splice(pick(queue.length),1)[0];
      button.textContent = queue.length ? 'Хто наступний?' : 'Новий раунд';
      note.textContent = 'Черга №' + (++round) + (queue.length ? ' · Залишилося ' + queue.length : ' · Усі зіграли!');
      return;
    } else {
      out.textContent = pick(2) ? 'Так' : 'Ні';
      button.textContent = 'Запитати ще раз';
    }
    note.textContent = 'Спроба №' + (++round);
  });
})();
