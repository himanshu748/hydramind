import type { Memory } from "./api";

export type PositionedNode = { memory: Memory; x: number; y: number };
export type Edge = { source: string; target: string };

/** Preserve Array.find's first-match semantics even if duplicate IDs appear. */
export function indexPositionedNodes(nodes: readonly PositionedNode[]): ReadonlyMap<string, PositionedNode> {
  const index = new Map<string, PositionedNode>();
  for (const node of nodes) {
    if (!index.has(node.memory.id)) index.set(node.memory.id, node);
  }
  return index;
}

export function edgeGeometry(edge: Edge, nodes: ReadonlyMap<string, PositionedNode>) {
  const source = nodes.get(edge.source);
  const target = nodes.get(edge.target);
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
