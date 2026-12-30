import { readFileSync } from 'node:fs';
import { writeFile } from 'node:fs/promises';

// Both the CLI and the extension accept untrusted plain data, never HTML.
function field(value, name, max) {
  if (typeof value !== 'string' || !value.trim() || value.length > max ||
      /[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]/u.test(value)) {
    throw new Error(`Invalid ${name} (nonempty plain text, at most ${max} characters)`);
  }
  return value.trim();
}

export function card(input) {
  const mode = input?.mode;
  if (!['single', 'multiple', 'free'].includes(mode)) throw new Error('Choose single, multiple or free');
  const { options = [], key = [] } = input;
  if (!Array.isArray(options) || !Array.isArray(key)) throw new Error('Expected arrays');
  if (mode === 'free') {
    if (options.length || key.length) throw new Error('Free recall has no options or key');
  } else {
    if (options.length < 2 || options.length > 6) throw new Error('Provide 2–6 choices');
    if (!key.length || (mode === 'single' && key.length !== 1) || new Set(key).size !== key.length ||
        !key.every(n => Number.isInteger(n) && n >= 1 && n <= options.length)) {
      throw new Error('Use distinct 1-based option numbers, exactly one for single choice');
    }
  }
  const labels = options.map(v => field(v, 'option', 240));
  if (new Set(labels.map(v => v.normalize('NFKC').toLowerCase())).size !== labels.length) {
    throw new Error('Use distinct option labels');
  }
  return Object.freeze({
    mode, question: field(input.question, 'question', 500),
    options: Object.freeze(labels), key: Object.freeze([...key].sort((a,b) => a-b)),
    reference: field(input.reference, 'reference', 1200), evidence: field(input.evidence, 'evidence', 800),
    hint: input.hint === undefined || input.hint === '' ? '' : field(input.hint, 'hint', 300),
  });
}

export function compare(c, selection) {
  if (!Array.isArray(selection) || new Set(selection).size !== selection.length ||
      selection.some(n => !Number.isInteger(n) || n < 1 || n > c.options.length) ||
      (c.mode === 'single' && selection.length > 1)) throw new Error('Invalid selection');
  const missed = c.key.filter(n => !selection.includes(n));
  const extra = selection.filter(n => !c.key.includes(n));
  if (!selection.length) return 'Self-check · 自行对照，不自动判分';
  if (!missed.length && !extra.length) return 'Matches the key · 与预设选择一致';
  return ['Different from the key · 与预设不同',
    missed.length && `Not selected / 漏选: ${missed.join(', ')}`,
    extra.length && `Outside key / 额外选择: ${extra.join(', ')}`].filter(Boolean).join(' · ');
}

const marker = '<script id="cards" type="application/json">';
function template() {
  return readFileSync(new URL('./play.html', import.meta.url), 'utf8');
}
export function demoCards() {
  const html = template();
  const start = html.indexOf(marker) + marker.length;
  return JSON.parse(html.slice(start, html.indexOf('</script>', start))).map(card);
}

export function render(input) {
  const html = template();
  const start = html.indexOf(marker);
  const end = html.indexOf('</script>', start);
  if (start < 0 || end < 0) throw new Error('Missing card template');
  const data = JSON.stringify([card(input)]).replaceAll('<', '\\u003c').replaceAll('>', '\\u003e')
    .replaceAll('&', '\\u0026').replaceAll('`', '\\u0060');
  return html.slice(0, start + marker.length) + data + html.slice(end);
}

export async function exportCard(input, path) {
  await writeFile(path, render(input), { encoding: 'utf8', flag: 'wx', mode: 0o600 });
}
