import { byId } from '../utils/dom.js';

export function createFitnessChart() {
  return new Chart(byId('chart-fitness'), {
    type: 'line',
    data: {
      labels: [],
      datasets: [
        {
          label: 'Mejor',
          data: [],
          borderColor: '#7f77dd',
          borderWidth: 2,
          pointRadius: 0,
          tension: 0.3
        },
        {
          label: 'Top 10%',
          data: [],
          borderColor: '#1d9e75',
          borderWidth: 1.5,
          pointRadius: 0,
          tension: 0.3,
          borderDash: [4, 2]
        },
        {
          label: 'Media',
          data: [],
          borderColor: '#7c7f96',
          borderWidth: 1,
          pointRadius: 0,
          tension: 0.3,
          borderDash: [2, 3]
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
          ticks: { color: '#7c7f96', maxTicksLimit: 8 },
          grid: { color: 'rgba(255,255,255,0.05)' }
        },
        y: {
          min: 0,
          max: 1,
          ticks: {
            color: '#7c7f96',
            callback: v => (v * 100).toFixed(0) + '%'
          },
          grid: { color: 'rgba(255,255,255,0.05)' }
        }
      }
    }
  });
}

export function appendFitnessPoint(chart, ev) {
  chart.data.labels.push(ev.gen);
  chart.data.datasets[0].data.push(ev.best_fitness);
  chart.data.datasets[1].data.push(ev.top10_mean);
  chart.data.datasets[2].data.push(ev.pop_mean);
  chart.update('none');
}