import assert from "node:assert/strict";
import { performance } from "node:perf_hooks";
import { edgeGeometry, indexPositionedNodes } from "../src/graphEdges.ts";

// Original GraphEdge endpoint lookups and path geometry, before indexing.
function baseline(edge, nodes) {
  const source = nodes.find((node) => node.memory.id === edge.source);
  const target = nodes.find((node) => node.memory.id === edge.target);
  if (!source || !target) return null;
  const startX = source.x + 90;
  const startY = source.y + 62;
  const endX = target.x + 90;
  const endY = target.y + 62;
  return {
    path: `M ${startX} ${startY} C ${startX} ${(startY + endY) / 2}, ${endX} ${(startY + endY) / 2}, ${endX} ${endY}`,
    labelX: (startX + endX) / 2,
    labelY: (startY + endY) / 2 - 8,
  };
}

const median = (samples) => [...samples].sort((a, b) => a - b)[Math.floor(samples.length / 2)];

for (const count of [100, 1000, 5000]) {
  const nodes = Array.from({ length: count }, (_, index) => ({
    memory: { id: String(index) }, x: 40 + (index % 4) * 220, y: 36 + Math.floor(index / 4) * 180,
  }));
  const edges = Array.from({ length: count * 2 }, (_, index) => ({
    source: String((index * 31) % count), target: index % 31 === 0 ? "missing" : String((index * 73 + 1) % count),
  }));
  const original = () => edges.map((edge) => baseline(edge, nodes));
  const indexed = () => {
    const index = indexPositionedNodes(nodes);
    return edges.map((edge) => edgeGeometry(edge, index));
  };
  assert.deepEqual(indexed(), original());
  // Alternate order to avoid systematically favoring one case; include index creation.
  const before = [], after = [];
  for (let trial = 0; trial < 7; trial++) {
    for (const [run, samples] of trial % 2 ? [[indexed, after], [original, before]] : [[original, before], [indexed, after]]) {
      const start = performance.now();
      const result = run();
      const elapsed = performance.now() - start;
      assert.equal(result.length, edges.length);
      samples.push(elapsed);
    }
  }
  console.log(JSON.stringify({ nodes: count, edges: edges.length, trials: 7, baselineMs: median(before), indexedMs: median(after), speedup: median(before) / median(after) }));
}
