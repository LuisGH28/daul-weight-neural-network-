import { byId } from '../utils/dom.js';
import { fitnessColor } from '../utils/colors.js';
import { formatIndividualFitness } from '../utils/formatters.js';

const popStrip = byId('pop-strip');

export function updatePopStrip(fitnessAll) {
  popStrip.innerHTML = fitnessAll.map((f, i) => `
    <div class="pop-cell"
      style="background:${fitnessColor(f)};opacity:${0.4 + f * 0.6}"
      title="${formatIndividualFitness(i, f)}">
    </div>
  `).join('');
}

export function updatePopulationCell(individual, fitness) {
  if (!popStrip.children[individual]) return;

  popStrip.children[individual].style.background = fitnessColor(fitness);
  popStrip.children[individual].style.opacity = 0.4 + fitness * 0.6;
  popStrip.children[individual].title = formatIndividualFitness(individual, fitness);
}