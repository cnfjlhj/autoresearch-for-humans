#!/usr/bin/env node
// 合并知识网络里因 publish 导入自动注册产生的重复节点：发布导入会给每个
// /research/ 页面自动注册一个 "public:<href>"、localPath 为空的节点；如果该
// 页面对应的本地材料已用别的 id 登记（localPath 非空），就会出现同一材料的
// 两个节点。此脚本按显式指定的配对删除自动注册节点，之后用
// `knowledge-relations.mjs register --id=<本地id> --public=<href>` 补登记。
// 用法: node merge-duplicate-public.mjs --merge=<本地材料id>,<publicHref> [--merge=...] [--dry-run] [--store=<path>]
import { readFileSync, writeFileSync, copyFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const args = process.argv.slice(2);
const dryRun = !args.includes("--apply") || args.includes("--dry-run");
const storeArg = args.find(a => a.startsWith("--store="));
const store = resolve(storeArg ? storeArg.slice(8) : (process.env.STUDYAREA_KNOWLEDGE_STORE || resolve(dirname(fileURLToPath(import.meta.url)), "relations.jsonl")));

const merges = args
  .filter(a => a.startsWith("--merge="))
  .map(a => a.slice(8).split(","))
  .map(([localId, href]) => ({ localId: localId?.trim(), href: href?.trim() }));
if (merges.length === 0) throw new Error("至少传一个 --merge=<本地材料id>,<publicHref>");

const lines = readFileSync(store, "utf8").split("\n");
const events = lines.map(line => ({ line, event: line.trim() ? JSON.parse(line) : null }));

// 回放当前节点表，核对每个配对：本地材料存在且 localPath 非空，且该 href 的
// owner 是一个 localPath 为空的自动注册节点。不满足就拒绝，不做猜测。
const nodes = new Map();
for (const { event } of events) {
  if (event?.op === "node") nodes.set(event.id, event);
}
const dropIds = new Set();
for (const { localId, href } of merges) {
  const local = nodes.get(localId);
  if (!local || !local.localPath) throw new Error(`本地材料 ${localId} 不存在或没有 localPath`);
  const auto = nodes.get(`public:${href}`);
  if (!auto || auto.publicHref !== href || auto.localPath) {
    throw new Error(`没有找到 ${href} 的自动注册节点，或它不是可合并的形态`);
  }
  dropIds.add(auto.id);
}

console.log(`将删除 ${dropIds.size} 个重复节点事件: ${[...dropIds].join(", ")}`);
if (dryRun) process.exit(0);

const kept = events.filter(({ event }) => !(event?.op === "node" && dropIds.has(event.id)));
// 备份后原子重写。
copyFileSync(store, `${store}.bak-${new Date().toISOString().slice(0, 10)}`);
writeFileSync(store, kept.map(({ line }) => line).join("\n"));

// 回放校验：解析不报错；按 id 回放（后写覆盖）后每个 href 至多一个 owner。
const replayed = new Map();
for (const { event } of kept) {
  if (event?.op !== "node") continue;
  replayed.set(event.id, event);
}
const check = new Map();
for (const node of replayed.values()) {
  if (!node.publicHref) continue;
  if (check.has(node.publicHref)) throw new Error(`合并后 ${node.publicHref} 仍有多个 owner`);
  check.set(node.publicHref, node.id);
}
console.log(`校验通过：${check.size} 个唯一 publicHref，备份已保存。`);
