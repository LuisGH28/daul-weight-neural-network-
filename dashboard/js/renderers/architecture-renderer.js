import { byId } from '../utils/dom.js';

export function drawArch(g) {
  const nHid = g.n_hid;
  const cIH = g.c_ih;
  const cHO = g.c_ho;
  const dual = g.use_dual !== false;

  const W = 280;
  const H = 120;
  const cols = [40, 140, 240];

  const layers = [
    { n: 6, label: '64 inputs', x: cols[0] },
    { n: Math.min(nHid, 8), label: `${nHid} ocultas`, x: cols[1] },
    { n: 4, label: '10 salidas', x: cols[2] }
  ];

  let html = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`;

  const ySrc = (n, i) => 15 + (i / Math.max(n - 1, 1)) * (H - 40);

  for (let i = 0; i < layers[0].n; i++) {
    for (let j = 0; j < layers[1].n; j++) {
      if (Math.random() > cIH) continue;
      const y1 = ySrc(layers[0].n, i);
      const y2 = ySrc(layers[1].n, j);

      html += `<line x1="${cols[0]}" y1="${y1}" x2="${cols[1]}" y2="${y2}"
        stroke="rgba(127,119,221,0.15)" stroke-width="0.8"/>`;

      if (dual) {
        html += `<line x1="${cols[0]}" y1="${y1}" x2="${cols[1]}" y2="${y2}"
          stroke="rgba(239,159,39,0.08)" stroke-width="1.5" stroke-dasharray="2 4"/>`;
      }
    }
  }

  for (let i = 0; i < layers[1].n; i++) {
    for (let j = 0; j < layers[2].n; j++) {
      if (Math.random() > cHO) continue;
      const y1 = ySrc(layers[1].n, i);
      const y2 = ySrc(layers[2].n, j);

      html += `<line x1="${cols[1]}" y1="${y1}" x2="${cols[2]}" y2="${y2}"
        stroke="rgba(29,158,117,0.2)" stroke-width="0.8"/>`;
    }
  }

  const colors = ['#378add', '#7f77dd', '#1d9e75'];

  layers.forEach((layer, li) => {
    for (let i = 0; i < layer.n; i++) {
      const y = ySrc(layer.n, i);
      html += `<circle cx="${layer.x}" cy="${y}" r="5"
        fill="${colors[li]}" stroke="${colors[li]}" stroke-width="1" fill-opacity="0.85"/>`;
    }

    html += `<text x="${layer.x}" y="${H - 4}" text-anchor="middle"
      fill="#7c7f96" font-size="10">${layer.label}</text>`;
  });

  if (dual) {
    html += `<text x="${W - 2}" y="12" text-anchor="end"
      fill="rgba(239,159,39,0.7)" font-size="9">w + fw (dual)</text>`;
  }

  html += '</svg>';
  byId('arch-svg-wrap').innerHTML = html;
}