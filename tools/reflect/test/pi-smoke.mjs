// Optional: node test/pi-smoke.mjs /absolute/path/to/pi-coding-agent/dist/index.js
// Uses the installed Pi loader, synthetic events and no model, session or credentials.
import assert from 'node:assert/strict';
import { isAbsolute } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const entry = process.argv[2];
assert(entry && isAbsolute(entry), 'Provide the absolute path to the installed Pi SDK dist/index.js');
const { DefaultResourceLoader, SettingsManager } = await import(pathToFileURL(entry));
const root = fileURLToPath(new URL('../', import.meta.url));
const loader = new DefaultResourceLoader({
  cwd: root, agentDir: root, settingsManager: SettingsManager.inMemory({}),
  noExtensions: true, noSkills: true, noContextFiles: true, noPromptTemplates: true,
  noThemes: true, additionalExtensionPaths: [root],
});
await loader.reload();
const loaded = loader.getExtensions();
assert.deepEqual(loaded.errors, []);
const [ext] = loaded.extensions;
const tool = ext.tools.get('reflect').definition;
const command = ext.commands.get('reflect');
const input = {
  mode: 'multiple', question: 'Which can be even?', options: ['2n', '2n+1', '2n+2'],
  key: [1, 3], reference: 'First and third', evidence: 'n is an integer.',
};
const ui = [];
const context = owner => ({
  hasUI: true, ui: { notify: message => ui.push(message) },
  sessionManager: { getSessionId: () => owner },
});
const a = context('a'), b = context('b');
async function emit(type, data = {}, ctx = a) {
  for (const handler of ext.handlers.get(type) ?? []) await handler({ type, ...data }, ctx);
}
async function propose() {
  await emit('agent_start');
  const result = await tool.execute('one', input, undefined, undefined, a);
  assert.deepEqual(result.details, { status: 'proposed', blocking: false });
  assert(!JSON.stringify(result).includes(input.reference));
  await emit('tool_execution_end', { toolCallId: 'one', toolName: 'reflect', isError: false });
}
async function finish(aborted = false, ctx = a) {
  await emit('turn_end', {
    outcome: 'completed', toolResults: [],
    message: { role: 'assistant', stopReason: 'stop', content: [{ type: 'text', text: 'Done.' }] },
  }, ctx);
  await emit('agent_settled', { aborted }, ctx);
}
await propose();
await finish(true);
await propose();
await finish(false, b);
await propose();
await emit('message_start', { message: { role: 'user' } });
await finish();
await propose();
assert.deepEqual(ui, []);
await finish();
await emit('agent_settled', { aborted: false });
assert.equal(ui.length, 1);
assert(!ui[0].includes(input.reference));
const id = ui[0].match(/\/reflect ([0-9a-f]+)/)[1];
await command.handler(`${id} reveal`, b);
assert.match(ui.at(-1), /Unavailable/);
await emit('agent_start');
await command.handler(`${id} 3,1`, a);
assert.match(ui.at(-1), /Matches the key/);
assert(ui.at(-1).includes(input.evidence));
await emit('session_tree');
await command.handler(`${id} reveal`, a);
assert.match(ui.at(-1), /Unavailable/);
console.log('PASS: no early, aborted, duplicate, stale or cross-session card; late answers work.');
