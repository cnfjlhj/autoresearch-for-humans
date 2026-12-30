#!/usr/bin/env node
// 剪掉知识网络里的“漂浮节点”：既没有本地材料（localPath 为空）、又没有被任何
// 关系引用的节点。这类节点通常来自 seed-public 的批量页面登记或手工登记后
// 从未建立联系的材料，只增加节点数和 suggest 噪音。合并/登记的正确流程不受
// 影响：需要关联某页面时重新 register 即可。
// 规则刻意保守：凡被任何 relation 引用、或包含 localPath 的节点一律保留。
// 用法: node prune-unreferenced-nodes.mjs [--dry-run] [--store=<path>]
//       [--drop-relations-with=<id> ...]  先解除与指定节点相关的全部关系
import { readFileSync, writeFileSync, copyFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const args = process.argv.slice(2);
const dryRun = !args.includes("--apply") || args.includes("--dry-run");
const storeArg = args.find(a => a.startsWith("--store="));
const store = resolve(storeArg ? storeArg.slice(8) : (process.env.STUDYAREA_KNOWLEDGE_STORE || resolve(dirname(fileURLToPath(import.meta.url)), "relations.jsonl")));

const lines = readFileSync(store, "utf8").split("\n");
const events = lines.map(line => ({ line, event: line.trim() ? JSON.parse(line) : null }));

const nodes = new Map();
const relations = [];
for (const { event } of events) {
  if (event?.op === "node") nodes.set(event.id, event);
  else if (event?.op === "relation") relations.push(event);
}

const dropIds = new Set(
  args.flatMap(arg => (arg.startsWith("--drop-relations-with=") ? [arg.slice("--drop-relations-with=".length)] : []))
);
let unlinked = 0;
const keptRelations = relations.filter(relation => {
  const touches = dropIds.has(relation.from) || dropIds.has(relation.to);
  if (touches) unlinked += 1;
  return !touches;
});
if (dropIds.size) {
  console.log(`已请求解除与以下节点的关系（共移除 ${unlinked} 条）：`);
  for (const id of dropIds) console.log(`  ${id}`);
}

const referenced = new Set();
for (const relation of keptRelations) {
  referenced.add(relation.from);
  referenced.add(relation.to);
}

const floating = [...nodes.values()].filter(
  node => !node.localPath && !referenced.has(node.id)
);
console.log(`共 ${nodes.size} 个节点、${relations.length} 条关系（保留 ${keptRelations.length} 条）；${floating.length} 个漂浮节点待剪：`);
for (const node of floating) {
  console.log(`  ${node.id}${node.publicHref ? ` (${node.publicHref})` : ""}`);
}
if (dryRun) process.exit(0);

const drop = new Set(floating.map(node => node.id));
const kept = events.filter(({ event }) => {
  if (event?.op === "node" && drop.has(event.id)) return false;
  if (event?.op === "relation" && (dropIds.has(event.from) || dropIds.has(event.to))) return false;
  return true;
});
copyFileSync(store, `${store}.bak-${new Date().toISOString().slice(0, 10)}`);
writeFileSync(store, kept.map(({ line }) => line).join("\n"));

// 回放校验：可解析；被保留关系的两端都存在；每个 publicHref 至多一个 owner。
const replayedNodes = new Map();
const replayedRelations = [];
for (const { event } of kept) {
  if (event?.op === "node") replayedNodes.set(event.id, event);
  else if (event?.op === "relation") replayedRelations.push(event);
}
for (const relation of replayedRelations) {
  if (!replayedNodes.has(relation.from) || !replayedNodes.has(relation.to)) {
    throw new Error(`剪枝后关系 ${relation.from} -> ${relation.to} 出现悬空端点`);
  }
}
const owners = new Map();
for (const node of replayedNodes.values()) {
  if (!node.publicHref) continue;
  if (owners.has(node.publicHref)) throw new Error(`剪枝后 ${node.publicHref} 仍有多个 owner`);
  owners.set(node.publicHref, node.id);
}
console.log(`校验通过：剩余 ${replayedNodes.size} 个节点、${replayedRelations.length} 条关系；备份已保存。`);
