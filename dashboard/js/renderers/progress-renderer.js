import { byId } from '../utils/dom.js';
import { formatSecondsFrom } from '../utils/formatters.js';

const genProg = byId('gen-prog');
const progLabel = byId('prog-label');
const progTime = byId('prog-time');

export function renderInitialProgress(nGenerations) {
  progLabel.textContent = `Gen 0 / ${nGenerations}`;
}

export function renderProgress(gen, totalGenerations, startedAt) {
  const pct = totalGenerations
    ? ((gen / totalGenerations) * 100).toFixed(1)
    : 0;

  genProg.style.width = pct + '%';
  progLabel.textContent = `Gen ${gen} / ${totalGenerations}`;
  progTime.textContent = formatSecondsFrom(startedAt);
}