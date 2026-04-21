import { dashboardState } from './state/dashboard-state.js';
import { byId } from './utils/dom.js';
import { connectEventStream } from './api/event-stream.js';

import { createFitnessChart, appendFitnessPoint } from './charts/fitness-chart.js';
import { createSessionChart, updateSessionChart } from './charts/session-chart.js';

import { renderGenerationNumber, renderGenerationMetrics } from './renderers/metrics-renderer.js';
import { renderInitialProgress, renderProgress } from './renderers/progress-renderer.js';
import { drawArch } from './renderers/architecture-renderer.js';
import { drawFlow } from './renderers/flow-renderer.js';
import { updateGenotype } from './renderers/genotype-renderer.js';
import { updatePopStrip, updatePopulationCell } from './renderers/population-renderer.js';
import { logSession } from './renderers/log-renderer.js';
import { renderFinalResult } from './renderers/final-banner-renderer.js';

const pill = byId('status-pill');

const fitnessChart = createFitnessChart();
const sessionChart = createSessionChart();

connectEventStream({
  onOpen: () => {
    pill.textContent = 'Conectado';
    pill.className = 'running';
    dashboardState.startedAt = Date.now();
  },

  onError: () => {
    pill.textContent = 'Sin conexión — corre server.py';
    pill.className = '';
  },

  onMessage: (ev) => {
    switch (ev.type) {
      case 'config':
        dashboardState.cfg = ev;
        renderInitialProgress(ev.n_generations);
        break;

      case 'gen_start': {
        dashboardState.currentGen = ev.gen;

        const humanGen = ev.gen + 1;

        renderGenerationNumber(humanGen);
        renderProgress(
          humanGen,
          dashboardState.cfg.n_generations,
          dashboardState.startedAt
        );
        break;
      }

      case 'session_start':
        if (ev.individual < 3) {
          drawFlow(ev);
          logSession(
            `[Gen ${ev.gen} | Ind ${ev.individual} | Sesión T${ev.session + 1}] ${ev.n_patterns} patrones`,
            'session'
          );
          if (ev.arch) {
            drawArch({ ...ev.arch, use_dual: ev.arch.use_dual });
          }
        }
        break;

      case 'epoch':
        if (ev.individual < 3) {
          const acc = ((ev.correct / ev.n) * 100).toFixed(1);
          logSession(
            `  época ${ev.epoch} | correctos ${ev.correct}/${ev.n} (${acc}%) | CE=${ev.ce}`,
            'epoch'
          );
        }
        break;

      case 'session_end':
        if (ev.individual < 3) {
          logSession(`   fin sesión T${ev.session + 1} en ${ev.epochs_run} épocas`, 'done');
        }
        break;

      case 'individual_done':
        updatePopulationCell(ev.individual, ev.fitness);
        break;

      case 'gen_end':
        renderGenerationMetrics(ev);
        appendFitnessPoint(fitnessChart, ev);

        if (ev.fitness_all) {
          updatePopStrip(ev.fitness_all);
        }

        if (ev.best_genotype) {
          updateGenotype(ev.best_genotype);
          drawArch(ev.best_genotype);
        }
        break;

      case 'final_result':
        renderFinalResult(ev);
        if (ev.session_accs && ev.session_accs.length) {
          updateSessionChart(sessionChart, ev.session_accs);
        }
        pill.textContent = 'Completado';
        pill.className = 'done';
        break;

      case 'done':
      case 'server_done':
        pill.textContent = 'Completado';
        pill.className = 'done';
        break;
    }
  }
});