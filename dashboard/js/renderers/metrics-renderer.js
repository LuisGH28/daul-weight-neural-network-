import { byId } from '../utils/dom.js';

const mGen = byId('m-gen');
const mBest = byId('m-best');
const mTop10 = byId('m-top10');
const mMean = byId('m-mean');

export function renderGenerationNumber(gen) {
  mGen.textContent = gen;
}

export function renderGenerationMetrics(ev) {
  mBest.textContent = (ev.best_fitness * 100).toFixed(2) + '%';
  mTop10.textContent = (ev.top10_mean * 100).toFixed(2) + '%';
  mMean.textContent = (ev.pop_mean * 100).toFixed(2) + '%';
}