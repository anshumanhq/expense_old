function initPie(id, rows) {
  const el = document.getElementById(id); if (!el || !rows || !rows.length) return;
  new Chart(el, {
    type: 'doughnut',
    data: {
      labels: rows.map(r => r.name),
      datasets: [{ data: rows.map(r => r.total_paise/100),
                   backgroundColor: rows.map(r => r.color || '#6366f1') }]
    },
    options: { responsive: true, maintainAspectRatio: false,
               plugins: { legend: { position: 'bottom' } } }
  });
}
function initLine(id, rows) {
  const el = document.getElementById(id); if (!el || !rows || !rows.length) return;
  new Chart(el, {
    type: 'line',
    data: {
      labels: rows.map(r => r.date),
      datasets: [
        { label: 'Expense', data: rows.map(r => r.expense), borderColor: '#dc2626', tension: 0.2 },
        { label: 'Income', data: rows.map(r => r.income), borderColor: '#16a34a', tension: 0.2 },
      ]
    },
    options: { responsive: true, maintainAspectRatio: false }
  });
}
document.addEventListener('DOMContentLoaded', () => {
  const t = document.getElementById('theme-toggle');
  const saved = localStorage.getItem('theme') || 'light';
  document.documentElement.setAttribute('data-theme', saved);
  if (t) t.addEventListener('click', () => {
    const cur = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', cur);
    localStorage.setItem('theme', cur);
  });
});