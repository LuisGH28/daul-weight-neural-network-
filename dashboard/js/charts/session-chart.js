import { byId } from '../utils/dom.js';

export function createSessionChart() {
  return new Chart(byId('chart-sessions'), {
    type: 'line',
    data: {
      labels: ['T1', 'T2', 'T3', 'T4', 'T5', 'T6'],
      datasets: [
        {
          label: 'Test acc',
          data: [],
          borderColor: '#ef9f27',
          borderWidth: 2,
          pointRadius: 4,
          pointBackgroundColor: '#ef9f27',
          tension: 0.2
        },
        {
          label: 'Target (Bullinaria)',
          data: [91.62, 93.47, 94.21, 94.60, 94.87, 95.07],
          borderColor: 'rgba(127,119,221,0.4)',
          borderWidth: 1,
          pointRadius: 2,
          borderDash: [4, 3],
          tension: 0.2
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      plugins: { legend: { display: false } },
      scales: {
        x: {
          ticks: { color: '#7c7f96' },
          grid: { color: 'rgba(255,255,255,0.05)' }
        },
        y: {
          min: 80,
          max: 100,
          ticks: {
            color: '#7c7f96',
            callback: v => v + '%'
          },
          grid: { color: 'rgba(255,255,255,0.05)' }
        }
      }
    }
  });
}

export function updateSessionChart(chart, sessionAccs) {
  chart.data.datasets[0].data = sessionAccs;
  chart.update();
}