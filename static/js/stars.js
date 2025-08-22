document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.stars').forEach(el => {
    const value = parseFloat(el.getAttribute('data-value') || '0');
    const pct = Math.max(0, Math.min(5, value)) / 5 * 100;
    el.style.setProperty('--width', pct + '%');
    el.title = value ? value + ' / 5' : 'Нет рейтинга';
  });
});
