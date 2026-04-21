import { byId } from '../utils/dom.js';

const finalBanner = byId('final-banner');
const finalAcc = byId('final-acc');
const finalSub = byId('final-sub');

export function renderFinalResult(ev) {
  finalBanner.style.display = 'block';
  finalAcc.textContent = `${ev.mean_acc.toFixed(2)}% ± ${ev.std_acc.toFixed(2)}%`;
  finalSub.textContent = `Accuracy final en test set · objetivo Bullinaria: ${ev.target_acc}%`;
}