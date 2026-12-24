// A line through the values of several batches, evenly spaced, with their average.
// Tapping or pointing anywhere chooses the nearest batch.

import { formatNumber } from "./fields.js";
import { html, nothing, svg } from "./vendor/lit-html/lit-html.js";

const HEIGHT = 230;
const MARGIN = { top: 14, right: 16, bottom: 30, left: 48 };

// Round numbers from below the smallest to above the largest value.
export function ticks(values) {
  const low = Math.min(...values);
  const high = Math.max(...values);
  const raw = (high - low || Math.abs(high) * 0.2 || 1) / 3;
  const power = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 5, 10].find((factor) => factor * power >= raw) * power;
  const first = Math.floor(low / step);
  const last = Math.max(Math.ceil(high / step), first + 1);
  return Array.from({ length: last - first + 1 }, (_, index) => Number(((first + index) * step).toPrecision(10)));
}

// points: [{value, day}], the oldest first; chosen: index of a point; choose(index)
export function lineChart({ label, points, average, chosen, choose, width }) {
  const marks = ticks(points.map((point) => point.value));
  const [low, high] = [marks[0], marks.at(-1)];
  const inner = width - MARGIN.left - MARGIN.right;
  const x = (index) => MARGIN.left + (points.length === 1 ? inner / 2 : 12 + (index * (inner - 24)) / (points.length - 1));
  const y = (value) => MARGIN.top + ((high - value) / (high - low)) * (HEIGHT - MARGIN.top - MARGIN.bottom);

  function onPointer(event) {
    const at = event.clientX - event.currentTarget.getBoundingClientRect().left;
    let nearest = 0;
    points.forEach((_, index) => {
      if (Math.abs(x(index) - at) < Math.abs(x(nearest) - at)) nearest = index;
    });
    if (nearest !== chosen) choose(nearest);
  }

  return html`
    <svg class="chart" role="img" aria-label=${label} height=${HEIGHT} viewBox="0 0 ${width} ${HEIGHT}" @pointerdown=${onPointer} @pointermove=${onPointer}>
      ${marks.map((mark) => svg`
        <line class="grid" x1=${MARGIN.left} x2=${width - MARGIN.right} y1=${y(mark)} y2=${y(mark)}></line>
        <text x=${MARGIN.left - 8} y=${y(mark) + 5} text-anchor="end">${formatNumber(mark)}</text>
      `)}
      <line class="average" x1=${MARGIN.left} x2=${width - MARGIN.right} y1=${y(average)} y2=${y(average)}></line>
      <line class="chosen-line" x1=${x(chosen)} x2=${x(chosen)} y1=${MARGIN.top} y2=${HEIGHT - MARGIN.bottom}></line>
      <polyline points=${points.map((point, index) => `${x(index)},${y(point.value)}`).join(" ")}></polyline>
      ${points.map((point, index) => svg`<circle cx=${x(index)} cy=${y(point.value)} r=${index === chosen ? 8 : 5}></circle>`)}
      <text x=${MARGIN.left} y=${HEIGHT - 8}>${points[0].day}</text>
      ${points.length > 1 ? svg`<text x=${width - MARGIN.right} y=${HEIGHT - 8} text-anchor="end">${points.at(-1).day}</text>` : nothing}
    </svg>
  `;
}
