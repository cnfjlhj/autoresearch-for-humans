import { randomBytes } from 'node:crypto';
import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Type } from 'typebox';
import { Text } from '@earendil-works/pi-tui';
import { card, compare, demoCards, exportCard } from './card.mjs';

const text = maxLength => Type.String({ minLength: 1, maxLength });
const schema = Type.Object({
  mode: Type.String({ enum: ['single', 'multiple', 'free'] }),
  question: text(500),
  options: Type.Optional(Type.Array(text(240), { minItems: 2, maxItems: 6 })),
  key: Type.Optional(Type.Array(Type.Integer({ minimum: 1, maximum: 6 }), {
    description: 'One-based option numbers. Omit key and options for free recall.',
    minItems: 1, maxItems: 6, uniqueItems: true,
  })),
  reference: text(1200), evidence: text(800), hint: Type.Optional(text(300)),
}, { additionalProperties: false });

function question(id, c) {
  const choices = c.options.map((v,i) => `${i+1}. ${v}`);
  const cmd = `/reflect ${id}`;
  const example = c.mode === 'single' ? '1' : c.mode === 'multiple' ? '1,2' : 'text …';
  return [`Reflect · ${c.mode} · ${id}`, c.question, ...choices,
    `${cmd} ${example}   |   ${cmd} export`,
    'Optional · 可略过。hint / reveal / dismiss'].join('\n');
}

// A proposal is not a prompt. Do not call a dialog, steer, follow up, terminate
// the main turn or send the learner's response to a model.
export default function reflect(pi) {
  const available = new Map();
  let pending, finalAnswer, muted = false;
  const resetRun = () => { pending = finalAnswer = undefined; };
  const clear = () => { resetRun(); available.clear(); };
  const remember = (ctx, c) => {
    const id = randomBytes(5).toString('hex');
    available.set(id, { owner: ctx.sessionManager.getSessionId(), c });
    if (available.size > 20) available.delete(available.keys().next().value);
    return id;
  };
  pi.on('session_start', () => { clear(); muted = false; });
  pi.on('session_shutdown', clear);
  pi.on('session_tree', clear);
  pi.on('agent_start', resetRun);
  pi.on('message_start', ({ message }) => {
    if (message.role === 'user') resetRun();
  });
  pi.registerTool({
    name: 'reflect', label: 'Reflect', exposure: 'model-only', parameters: schema,
    description: 'Propose one optional recall card for a transferable insight or an explicit request. Give the full answer normally; never wait for a reply. Skip routine work, emergencies, declined practice, uncertain claims and material the learner already explained. No secrets or permissions. Supply a reasoned reference and its evidence in advance.',
    // Do not print the prewritten key in Pi's tool row. Raw arguments are still
    // part of normal provider/session history and visible to RPC clients.
    renderCall(_args, theme) {
      return new Text(theme.fg('toolTitle', 'Reflect'), 0, 0);
    },
    async execute(callId, input, signal, _onUpdate, ctx) {
      let status = 'skipped';
      if (!muted && ctx.hasUI && !pending && !signal?.aborted) {
        const c = card(input);
        const duplicate = [...available.values()].some(item =>
          item.c.question === c.question && item.c.evidence === c.evidence);
        if (!duplicate) {
          pending = { callId, owner: ctx.sessionManager.getSessionId(), c, accepted: false };
          status = 'proposed';
        }
      }
      return { content: [{ type: 'text', text: `${status}. Continue the main task. Do not wait or retry.` }],
        details: { status, blocking: false } };
    },
  });
  pi.on('tool_execution_end', event => {
    if (pending?.callId === event.toolCallId && event.toolName === 'reflect') {
      if (event.isError) resetRun();
      else pending.accepted = true;
    }
  });
  pi.on('turn_end', event => {
    const msg = event.message;
    finalAnswer = event.outcome === 'completed' && msg.role === 'assistant' && msg.stopReason === 'stop' &&
      event.toolResults.length === 0 && msg.content.some(b => b.type === 'text' && b.text.trim());
  });
  pi.on('agent_settled', (event, ctx) => {
    const proposal = pending;
    const deliver = finalAnswer && !event.aborted && !muted && ctx.hasUI && proposal?.accepted &&
      proposal.owner === ctx.sessionManager.getSessionId();
    resetRun();
    if (!deliver) return;
    const id = remember(ctx, proposal.c);
    ctx.ui.notify(`Reflect · Optional / 可稍后回答 · /reflect ${id}\n${proposal.c.question}`, 'info');
  });

  pi.registerCommand('reflect', {
    description: 'Optional recall: /reflect demo | ID [1,3 | text … | hint | reveal | export | dismiss] | off | on',
    async handler(raw, ctx) {
      if (!ctx.hasUI) return;
      const notify = message => ctx.ui.notify(message, 'info');
      const args = raw.trim();
      if (args === 'off' || args === 'on') {
        muted = args === 'off';
        if (muted) clear();
        return notify(muted ? 'Reflect off · 本次会话不再出卡' : 'Reflect on · 可以出卡');
      }
      if (muted) return notify('Reflect off · /reflect on');
      if (args === 'demo') {
        const samples = demoCards();
        for (const c of samples) {
          if (![...available.values()].some(item => item.c.question === c.question)) remember(ctx, c);
        }
      }
      const owner = ctx.sessionManager.getSessionId();
      if (!args || args === 'demo') {
        const items = [...available].filter(([,v]) => v.owner === owner).reverse();
        return notify(items.map(([id,v]) => `/reflect ${id} · ${v.c.mode} · ${v.c.question.slice(0,60)}`).join('\n') ||
          'No cards · 暂无卡片。/reflect demo');
      }
      const [id, ...words] = args.split(/\s+/);
      const item = available.get(id);
      if (!item || item.owner !== owner) return notify('Unavailable in this session · 卡片已失效');
      const { c } = item;
      const action = words.join(' ');
      if (!action) return notify(question(id,c));
      if (action === 'dismiss') {
        available.delete(id);
        return notify('Dismissed · 已收起');
      }
      if (action === 'hint') return notify(c.hint || 'No hint · 未设置提示');
      if (action === 'export') {
        const folder = await mkdtemp(join(tmpdir(), 'reflect-'));
        const path = join(folder, 'card.html');
        await exportCard(c, path);
        if (available.get(id) === item) notify(`Offline HTML · 含参考答案，请勿公开分享私人内容：${path}`);
        return;
      }
      let picks = [];
      if (action !== 'reveal' && !/^text .+/u.test(action)) {
        if (!/^[1-6](?:\s*[,，]\s*[1-6])*$/.test(action)) return notify(question(id,c));
        picks = action.split(/[,，]/).map(Number);
      }
      let status;
      try { status = compare(c, picks); }
      catch { return notify('Invalid choices · 选择无效，请检查编号和题型'); }
      const key = c.key.map(n => `${n}. ${c.options[n-1]}`);
      notify([`Reflect · ${id} · ${status}`, ...key, c.reference, `Evidence / 依据: ${c.evidence}`].join('\n'));
    },
  });
}
