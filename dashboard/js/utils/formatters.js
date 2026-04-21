export function formatPercent(value, decimals = 2) {
  return `${(value * 100).toFixed(decimals)}%`;
}

export function formatSecondsFrom(startedAt) {
  const elapsed = ((Date.now() - startedAt) / 1000).toFixed(0);
  return `${elapsed}s transcurridos`;
}

export function formatSessionLabel(sessionIndex) {
  return `T${sessionIndex + 1}`;
}

export function formatIndividualFitness(index, fitness) {
  return `Ind ${index}: ${(fitness * 100).toFixed(1)}%`;
}