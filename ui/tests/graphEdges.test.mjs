import assert from "node:assert/strict";
import { test } from "node:test";
import { edgeGeometry, indexPositionedNodes } from "../src/graphEdges.ts";

const positioned = (id, x, y) => ({ memory: { id }, x, y });

test("computes unchanged path and label coordinates", () => {
  const nodes = indexPositionedNodes([positioned("a", 40, 36), positioned("b", 260, 216)]);
  assert.deepEqual(edgeGeometry({ source: "a", target: "b" }, nodes), {
    path: "M 130 98 C 130 188, 350 188, 350 278",
    labelX: 240,
    labelY: 180,
  });
  assert.deepEqual(edgeGeometry({ source: "a", target: "a" }, nodes), {
    path: "M 130 98 C 130 98, 130 98, 130 98",
    labelX: 130,
    labelY: 90,
  });
});

test("preserves first match for duplicate IDs and hides missing edges", () => {
  const first = positioned("x", -40, -10);
  const nodes = indexPositionedNodes([first, positioned("x", 400, 200)]);
  assert.equal(nodes.get("x"), first);
  assert.equal(edgeGeometry({ source: "x", target: "missing" }, nodes), null);
  assert.equal(edgeGeometry({ source: "missing", target: "x" }, nodes), null);
  assert.equal(edgeGeometry({ source: "x", target: "x" }, indexPositionedNodes([])), null);
});
