#!/usr/bin/env node
/* eslint-disable no-console */
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath, pathToFileURL } from "node:url";

const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const defaultStore = path.resolve(process.env.STUDYAREA_KNOWLEDGE_STORE || path.join(repo, "knowledge-map/relations.jsonl"));
export const RELATION_KINDS = Object.freeze({
  "same-question": "研究相同问题",
  complementary: "可能互补",
  contrast: "可能存在分歧",
  "follow-up": "可能存在前后发展关系",
  "method-comparison": "方法对比",
});
const locatorPattern = /^(summary|#[A-Za-z][A-Za-z0-9_.:-]*)$/;
const hrefPattern = /^\/research\/(?:[a-zA-Z0-9][a-zA-Z0-9._-]*\/){2,}$/;

export function canonicalHref(href) {
  if (typeof href !== "string" || !hrefPattern.test(href)) return null;
  if (href.split("/").some(part => part === "." || part === "..")) return null;
  return href;
}

// A public explanation is one plain-text sentence. It must never carry
// markup, control characters, local paths or internal store hints, and it is
// fully independent of the private note field.
export function validatePublicExplanation(value) {
  if (typeof value !== "string") return null;
  const text = value.trim();
  if (!text || text.length > 240) return null;
  if (/[\u0000-\u001f\u007f\u2028\u2029]/.test(value)) return null;
  if (text.includes("\\") || /<[a-zA-Z!?/]/.test(text)) return null;
  if (/\/[A-Za-z0-9_.-]+\//.test(text)) return null;
  if (/studyarea|researchworld/i.test(text)) return null;
  return text;
}

function resolvedPath(value) {
  const absolute = path.resolve(value);
  let ancestor = absolute;
  while (!fs.existsSync(ancestor)) {
    const parent = path.dirname(ancestor);
    if (parent === ancestor) break;
    ancestor = parent;
  }
  return path.resolve(fs.realpathSync(ancestor), path.relative(ancestor, absolute));
}

function assertStoreOutsideBlog(store, root) {
  if (!root) return;
  const relative = path.relative(resolvedPath(root), resolvedPath(store));
  if (relative === "" || (!relative.startsWith(`..${path.sep}`) && relative !== ".." && !path.isAbsolute(relative))) {
    throw new Error("本地关系资产不能放在博客仓库内。");
  }
}

function parseAttributes(tag) {
  const attrs = {};
  for (const match of tag.matchAll(/([\w:-]+)\s*=\s*(["'])(.*?)\2/g)) {
    attrs[match[1].toLowerCase()] = match[3];
  }
  return attrs;
}

function parsePublicPage(html) {
  const visible = html.replace(/<!--[\s\S]*?-->/g, "").replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1\s*>/gi, "");
  const meta = {};
  for (const tag of visible.match(/<meta\b[^>]*>/gi) ?? []) {
    const attrs = parseAttributes(tag);
    if (attrs.name) meta[attrs.name.toLowerCase()] = attrs.content ?? "";
  }
  if (meta["research-hidden"] === "true") return null;
  // 配套实录页（research-verbatim-body=transcript）属于其讲义材料，不作为独立公开材料登记或导出。
  if (meta["research-verbatim-body"] === "transcript") return null;
  const title = meta["research-title"] || (visible.match(/<title\b[^>]*>([\s\S]*?)<\/title>/i)?.[1] ?? "").replace(/<[^>]+>/g, "").trim();
  return { html: visible, title, description: meta["research-description"] ?? "", tags: (meta["research-tags"] ?? "").split(",").map(value => value.trim()).filter(Boolean) };
}

function readPublicPage(root, href, published = false) {
  if (!canonicalHref(href)) return null;
  const relative = `public${href}index.html`;
  if (published) {
    const result = spawnSync("git", ["show", `refs/remotes/origin/main:${relative}`], {
      cwd: root,
      encoding: "utf8",
      maxBuffer: 20 * 1024 * 1024,
    });
    return result.status === 0 ? parsePublicPage(result.stdout) : null;
  }
  try {
    return parsePublicPage(fs.readFileSync(path.join(root, relative), "utf8"));
  } catch (error) {
    if (error.code === "ENOENT") return null;
    throw error;
  }
}

function hasEvidence(page, locator) {
  if (!locatorPattern.test(locator)) return false;
  if (locator === "summary") return Boolean(page.description.trim());
  const wanted = locator.slice(1);
  for (const tag of page.html.match(/<[^!/?][^>]*>/g) ?? []) {
    if (parseAttributes(tag).id === wanted) return true;
  }
  return false;
}

function parseStore(store) {
  if (!fs.existsSync(store)) return null;
  const nodes = new Map();
  const relations = new Map();
  const lines = fs.readFileSync(store, "utf8").split("\n");
  for (const [index, line] of lines.entries()) {
    if (!line.trim()) continue;
    let event;
    try {
      event = JSON.parse(line);
    } catch {
      throw new Error(`关系记录第 ${index + 1} 行无法解析；未导出任何数据。`);
    }
    if (event.version !== 1) throw new Error(`不支持关系记录第 ${index + 1} 行的版本。`);
    if (event.op === "node" && typeof event.id === "string") nodes.set(event.id, event);
    else if (event.op === "relation" && typeof event.from === "string" && typeof event.to === "string") {
      relations.set(JSON.stringify([event.from, event.to, event.kind]), event);
    } else throw new Error(`关系记录第 ${index + 1} 行格式无效；未导出任何数据。`);
  }
  return { nodes, relations: [...relations.values()] };
}

function appendEvent(store, event) {
  fs.mkdirSync(path.dirname(store), { recursive: true });
  fs.appendFileSync(store, `${JSON.stringify({ version: 1, ...event })}\n`, { mode: 0o600 });
}

export function validateLocalStore({ store = defaultStore, root = null } = {}) {
  assertStoreOutsideBlog(store, root);
  return parseStore(store) !== null;
}

// Importing a public-page draft can register its public metadata locally, but
// it never creates a relation or publishes a page by itself.
export function registerImportedPage({ store = defaultStore, source, root = null }) {
  if (!root) throw new Error("Explicit blog root required.");
  assertStoreOutsideBlog(store, root);
  const data = parseStore(store);
  const href = canonicalHref(source);
  if (!data || !href) return { status: "skipped" };
  const matches = [...data.nodes.values()].filter(node => node.publicHref === href);
  if (matches.length > 1) return { status: "duplicate-public-mapping" };
  if (matches.length === 1) return { status: "unchanged" };
  const page = readPublicPage(root, href);
  if (!page?.title) return { status: "skipped" };
  const id = `public:${href}`;
  const previous = data.nodes.get(id);
  if (previous?.publicHref && previous.publicHref !== href) return { status: "duplicate-public-mapping" };
  appendEvent(store, previous
    ? { ...previous, op: "node", publicHref: href }
    : { op: "node", id, title: page.title, summary: page.description, tags: page.tags, publicHref: href, localPath: "" });
  return { status: "registered" };
}

export function projectCandidates(storeData, sourceHref, root) {
  const source = canonicalHref(sourceHref);
  if (!storeData || !source) return { registered: false, candidates: [] };
  const owners = [...storeData.nodes.values()].filter(node => node.publicHref === source);
  if (owners.length !== 1) return { registered: false, candidates: [] };
  const sourcePage = readPublicPage(root, source);
  if (!sourcePage) return { registered: false, candidates: [] };
  const candidates = [];
  const seen = new Set();
  for (const relation of storeData.relations) {
    if (relation.publicCandidate !== true) continue;
    if (!Object.hasOwn(RELATION_KINDS, relation.kind)) continue;
    const ownerIsFrom = relation.from === owners[0].id;
    const ownerIsTo = relation.to === owners[0].id;
    if (!ownerIsFrom && !ownerIsTo) continue;
    const target = storeData.nodes.get(ownerIsFrom ? relation.to : relation.from);
    const targetHref = canonicalHref(target?.publicHref);
    if (!targetHref || targetHref === source) continue;
    const targetOwners = [...storeData.nodes.values()].filter(node => node.publicHref === targetHref);
    if (targetOwners.length !== 1) continue;
    const sourceEvidence = ownerIsFrom ? relation.sourceEvidence : relation.targetEvidence;
    const targetEvidence = ownerIsFrom ? relation.targetEvidence : relation.sourceEvidence;
    const targetPage = readPublicPage(root, targetHref, true);
    if (!targetPage || !hasEvidence(sourcePage, sourceEvidence) || !hasEvidence(targetPage, targetEvidence)) continue;
    // Re-validate here so a stale or hand-edited local event can never push
    // markup or private path hints into a public asset; invalid or missing
    // explanations simply degrade to the default map wording.
    const publicExplanation = validatePublicExplanation(relation.publicExplanation);
    const item = {
      target: targetHref,
      kind: relation.kind,
      sourceEvidence,
      targetEvidence,
    };
    if (publicExplanation) item.publicExplanation = publicExplanation;
    const key = JSON.stringify(item);
    if (!seen.has(key)) { seen.add(key); candidates.push(item); }
  }
  candidates.sort((a, b) => JSON.stringify(a).localeCompare(JSON.stringify(b)));
  return { registered: true, candidates };
}

export function exportPage({ store = defaultStore, source, root = null, dryRun = false }) {
  if (!root) throw new Error("Explicit blog root required.");
  assertStoreOutsideBlog(store, root);
  const data = parseStore(store);
  if (data) {
    const ownerIds = new Set([...data.nodes.values()].filter(node => node.publicHref === source).map(node => node.id));
    const hasPublicCandidates = data.relations.some(relation => relation.publicCandidate === true && (ownerIds.has(relation.from) || ownerIds.has(relation.to)));
    if (hasPublicCandidates) {
      const result = spawnSync("git", ["rev-parse", "--verify", "refs/remotes/origin/main"], { cwd: root, stdio: "ignore" });
      if (result.status !== 0) return { status: "blocked-no-public-snapshot", candidates: 0 };
    }
  }
  const projection = projectCandidates(data, source, root);
  if (!projection.registered) return { status: "skipped", candidates: 0 };
  const dir = path.join(root, "public", ...source.slice(1).split("/"));
  if (!fs.existsSync(path.join(dir, "index.html"))) return { status: "skipped", candidates: 0 };
  const researchRoot = resolvedPath(path.join(root, "public", "research"));
  const relativeDir = path.relative(researchRoot, resolvedPath(dir));
  if (relativeDir === "" || relativeDir === ".." || relativeDir.startsWith(`..${path.sep}`) || path.isAbsolute(relativeDir)) {
    throw new Error("公开目录指向站点范围之外；未写入关系资产。");
  }
  const file = path.join(dir, "knowledge-relations.json");
  try {
    if (fs.lstatSync(file).isSymbolicLink()) throw new Error("已有关系资产是符号链接；为避免覆盖其他文件，已停止。");
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
  }
  const output = `${JSON.stringify({ version: 1, generator: "studyarea-knowledge-relations", candidates: projection.candidates }, null, 2)}\n`;
  const previous = fs.existsSync(file) ? fs.readFileSync(file, "utf8") : null;
  if (previous !== null) {
    let managed;
    try { managed = JSON.parse(previous).generator === "studyarea-knowledge-relations"; } catch { managed = false; }
    if (!managed) throw new Error("已有关系文件不是本程序创建的；为避免覆盖，已停止。");
  }
  if (output === previous || (previous === null && projection.candidates.length === 0)) return { status: "unchanged", candidates: projection.candidates.length, file };
  if (!dryRun) fs.writeFileSync(file, output, "utf8");
  return { status: dryRun ? "would-update" : "updated", candidates: projection.candidates.length, file };
}

function words(text) {
  const value = text.toLocaleLowerCase();
  const tokens = new Set(value.match(/[a-z0-9]+(?:[-_][a-z0-9]+)*/g) ?? []);
  for (const match of value.matchAll(/[\u3400-\u9fff]{2,}/g)) {
    for (let i = 0; i < match[0].length - 1; i += 1) tokens.add(match[0].slice(i, i + 2));
  }
  return tokens;
}

export function suggestNodes(storeData, query, exclude = "", limit = 10) {
  if (!storeData) return [];
  const tokens = words(query);
  return [...storeData.nodes.values()].filter(node => node.id !== exclude).map(node => {
    const found = words([node.title, node.summary ?? "", ...(node.tags ?? [])].join(" "));
    const score = [...tokens].filter(token => found.has(token)).length;
    return { id: node.id, title: node.title, summary: node.summary ?? "", publicHref: node.publicHref ?? "", score };
  }).filter(node => node.score > 0).sort((a, b) => b.score - a.score || a.id.localeCompare(b.id)).slice(0, limit);
}

function readOptions(args) {
  const result = {};
  for (let i = 0; i < args.length; i += 1) {
    const arg = args[i];
    if (!arg.startsWith("--")) throw new Error(`不支持的位置参数：${arg}`);
    const equal = arg.indexOf("=");
    const key = arg.slice(2, equal < 0 ? undefined : equal);
    const value = equal >= 0 ? arg.slice(equal + 1) : args[i + 1] && !args[i + 1].startsWith("--") ? args[++i] : true;
    result[key] = value;
  }
  return result;
}

function required(opts, name) {
  if (typeof opts[name] !== "string" || !opts[name].trim()) throw new Error(`缺少 --${name}`);
  return opts[name].trim();
}

function main(args) {
  const command = args.shift();
  const opts = readOptions(args);
  const store = path.resolve(typeof opts.store === "string" ? opts.store : defaultStore);
  const blogRoot = typeof opts["blog-root"] === "string" ? opts["blog-root"] : process.env.STUDYAREA_BLOG_ROOT;
  const root = blogRoot ? path.resolve(blogRoot) : null;
  if (["seed-public", "export", "sync-public"].includes(command) && !root) throw new Error("Explicit --blog-root or STUDYAREA_BLOG_ROOT required for projection.");
  assertStoreOutsideBlog(store, root);
  if (command === "register") {
    const id = required(opts, "id");
    const title = required(opts, "title");
    const data = parseStore(store);
    const previous = data?.nodes.get(id);
    const publicHref = typeof opts.public === "string" ? canonicalHref(opts.public) : previous?.publicHref ?? "";
    if (opts.public && !publicHref) throw new Error("--public 必须是规范的 /research/.../ 地址。");
    if (publicHref && data && [...data.nodes.values()].some(node => node.id !== id && node.publicHref === publicHref)) {
      throw new Error("该公开地址已对应另一材料；请先合并版本，避免重复。");
    }
    appendEvent(store, {
      op: "node",
      id,
      title,
      summary: typeof opts.summary === "string" ? opts.summary : previous?.summary ?? "",
      publicHref,
      tags: typeof opts.tags === "string" ? opts.tags.split(",").map(s => s.trim()).filter(Boolean) : previous?.tags ?? [],
      localPath: typeof opts.local === "string" ? opts.local : previous?.localPath ?? "",
    });
    console.log("材料已登记在本地关系资产中。");
  } else if (command === "seed-public") {
    const graphFile = path.resolve(typeof opts.graph === "string" ? opts.graph : path.join(root, "dist/research/network/index.html"));
    const html = fs.readFileSync(graphFile, "utf8");
    const match = html.match(/<script\b(?=[^>]*\bid=["']graph-data["'])[^>]*>([\s\S]*?)<\/script>/i);
    if (!match) throw new Error("未找到地图数据；请先构建博客。 ");
    const graph = JSON.parse(match[1]);
    if (!Array.isArray(graph.nodes)) throw new Error("地图数据格式无效。");
    const data = parseStore(store);
    const existing = new Map([...(data?.nodes.values() ?? [])].filter(node => node.publicHref).map(node => [node.publicHref, node]));
    let added = 0;
    let enriched = 0;
    for (const node of graph.nodes) {
      const href = canonicalHref(node.path);
      if (!href || !readPublicPage(root, href, true) || typeof node.title !== "string") continue;
      const old = existing.get(href);
      const summary = typeof node.description === "string" ? node.description : "";
      if (old) {
        if (old.id === `public:${href}` && !old.localPath && !old.summary && summary) {
          appendEvent(store, { ...old, summary });
          enriched += 1;
        }
        continue;
      }
      const entry = { op: "node", id: `public:${href}`, title: node.title, summary, publicHref: href, tags: [node.topic, node.series].filter(value => typeof value === "string" && value), localPath: "" };
      appendEvent(store, entry);
      existing.set(href, entry);
      added += 1;
    }
    console.log(`已登记 ${added} 个公开页面，补充 ${enriched} 个公开摘要；不会读取私人材料。`);
  } else if (command === "link") {
    const from = required(opts, "from");
    const to = required(opts, "to");
    const kind = required(opts, "kind");
    const sourceEvidence = required(opts, "source-evidence");
    const targetEvidence = required(opts, "target-evidence");
    const data = parseStore(store);
    if (!data?.nodes.has(from) || !data.nodes.has(to) || from === to) throw new Error("两端必须是已登记的不同材料。");
    if (!Object.hasOwn(RELATION_KINDS, kind)) throw new Error("未知关系类型。");
    const publicCandidate = opts["public-candidate"] === true;
    if (publicCandidate && (!locatorPattern.test(sourceEvidence) || !locatorPattern.test(targetEvidence))) {
      throw new Error("公开候选的两端出处必须是 summary 或 #章节锚点。");
    }
    const explanationInput = opts["public-explanation"];
    if (explanationInput !== undefined && !publicCandidate) {
      throw new Error("--public-explanation 仅可与 --public-candidate 一起使用。");
    }
    const publicExplanation = explanationInput === undefined ? null : validatePublicExplanation(explanationInput);
    if (explanationInput !== undefined && publicExplanation === null) {
      throw new Error("--public-explanation 必须是非空、不超过 240 字的单行纯文本，不得包含 HTML、控制字符、本地路径或内部目录提示。");
    }
    appendEvent(store, {
      op: "relation",
      from,
      to,
      kind,
      sourceEvidence,
      targetEvidence,
      publicCandidate,
      ...(publicExplanation ? { publicExplanation } : {}),
      note: typeof opts.note === "string" ? opts.note : "",
    });
    console.log(publicCandidate ? "候选联系已记录；仅在两端和出处满足公开条件时导出。" : "本地联系已记录；不会公开。");
  } else if (command === "suggest") {
    const data = parseStore(store);
    const node = typeof opts.id === "string" ? data?.nodes.get(opts.id) : null;
    const query = typeof opts.query === "string" ? opts.query : node ? [node.title, node.summary ?? "", ...(node.tags ?? [])].join(" ") : "";
    if (!query) throw new Error("请提供 --query 或已登记的 --id。");
    // Results are candidates for the Agent to inspect, not validated relations.
    console.log(JSON.stringify(suggestNodes(data, query, node?.id ?? ""), null, 2));
  } else if (command === "show") {
    const id = required(opts, "id");
    const data = parseStore(store);
    if (!data?.nodes.has(id)) throw new Error("材料尚未登记。");
    const relations = data.relations.filter(relation => relation.from === id || relation.to === id).map(relation => ({
      ...relation,
      fromTitle: data.nodes.get(relation.from)?.title ?? "",
      toTitle: data.nodes.get(relation.to)?.title ?? "",
    }));
    console.log(JSON.stringify(relations, null, 2));
  } else if (command === "sync-public") {
    const data = parseStore(store);
    if (!data) { console.log("尚无本地关系资产；未修改博客。"); return; }
    const snapshot = spawnSync("git", ["rev-parse", "--verify", "refs/remotes/origin/main"], { cwd: root, stdio: "ignore" });
    if (snapshot.status !== 0) throw new Error("缺少 origin/main 快照；未修改博客关系资产。");
    const hrefs = [...new Set([...data.nodes.values()].map(node => canonicalHref(node.publicHref)).filter(Boolean))];
    const eligible = hrefs.filter(href => readPublicPage(root, href, true) && readPublicPage(root, href));
    // Preflight all files to avoid overwriting a non-managed asset partway through.
    for (const source of eligible) exportPage({ store, source, root, dryRun: true });
    let changed = 0;
    for (const source of eligible) {
      const result = exportPage({ store, source, root, dryRun: opts["dry-run"] === true });
      if (result.status === "updated" || result.status === "would-update") changed += 1;
    }
    console.log(`公开关系同步：${changed} 个页面${opts["dry-run"] === true ? "待更新" : "已更新"}；尚未发布。`);
  } else if (command === "export") {
    const source = required(opts, "source");
    if (!canonicalHref(source)) throw new Error("--source 必须是规范的 /research/.../ 地址。");
    const result = exportPage({ store, source, root, dryRun: opts["dry-run"] === true });
    console.log(`知识关系同步：${result.status}；公开候选 ${result.candidates} 条。`);
  } else {
    throw new Error("命令：register、seed-public、link、suggest、show、export、sync-public；各参数使用 --name=value。");
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  try { main(process.argv.slice(2)); } catch (error) { console.error(error.message); process.exitCode = 1; }
}
