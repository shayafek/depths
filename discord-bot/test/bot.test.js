// A small fake Discord, and the whole bot running against it.
import test from 'node:test';
import assert from 'node:assert/strict';
import bot from '../src/index.js';
import { dig, FINDS } from '../src/game.js';
import { COMMANDS } from '../src/commands.js';

const keys = await crypto.subtle.generateKey({ name: 'Ed25519' }, true, ['sign', 'verify']);
const toHex = b => Buffer.from(b).toString('hex');
const verify_key = toHex(await crypto.subtle.exportKey('raw', keys.publicKey));
const TEAM = (8192n | 32n | 4n | 2n | (1n << 40n)).toString();

let n = 5000, D;
const id = () => String(++n);
function fresh() {
  D = { calls: [], guild: { id: '1', name: 'Depths', owner_id: '9', system_channel_flags: 1, roles: [{ id: '1', name: '@everyone', position: 0 }, { id: '20', name: 'Owner', position: 9 }, { id: '21', name: 'Moderator', position: 5 }, { id: '22', name: 'News Pings', position: 1 }] },
    channels: ['welcome', 'discord-notices', 'giveaways', 'announcements', 'team-chat'].map(name => ({ id: 'c-' + name, name, type: 0, parent_id: 'p', position: 0, permission_overwrites: name === 'giveaways' ? [{ id: '1', type: 0, allow: '0', deny: '1024' }] : [] })),
    messages: {}, members: new Set(['9', '50', '51', '52', '60']), bans: [] };
}
const msgs = c => D.messages[c] ??= [];
globalThis.fetch = async (url, o) => {
  const path = url.replace('https://discord.com/api/v10', ''), [p, query] = path.split('?'), b = o.body && JSON.parse(o.body), k = o.method + ' ' + p;
  D.calls.push({ k, b }); let m;
  const ok = x => new Response(x === undefined ? null : JSON.stringify(x), { status: x === undefined ? 204 : 200 }), no = (s, message) => new Response(JSON.stringify({ message }), { status: s });
  if (D.limit) { D.limit--; return new Response(JSON.stringify({ retry_after: 0.01 }), { status: 429 }); }
  if (k === 'GET /applications/@me') return ok({ id: '77', verify_key });
  if (k === 'PATCH /applications/@me') { D.endpoint = b.interactions_endpoint_url; return ok({}); }
  if (k === 'GET /users/@me') return ok({ id: '77', avatar: null });
  if (k === 'PATCH /users/@me') return ok({});
  if (k === 'GET /users/@me/guilds') return ok([{ id: '1', name: 'Depths' }]);
  if (k === 'GET /guilds/1') return ok(D.guild);
  if (k === 'PATCH /guilds/1') { Object.assign(D.guild, b); return ok(D.guild); }
  if (k === 'GET /guilds/1/channels') return ok(D.channels);
  if (k === 'POST /guilds/1/channels') { const c = { id: 'c-' + b.name, ...b }; D.channels.push(c); return ok(c); }
  if (k === 'PUT /applications/77/guilds/1/commands') { D.commands = b; return ok(b); }
  if (m = k.match(/^PATCH \/channels\/([\w-]+)$/)) { Object.assign(D.channels.find(c => c.id === m[1]), b); return ok({}); }
  if (m = k.match(/^GET \/channels\/([\w-]+)\/messages$/)) return ok([...msgs(m[1])].reverse().slice(0, Number(new URLSearchParams(query).get('limit'))));
  if (m = k.match(/^POST \/channels\/([\w-]+)\/messages$/)) { assert.ok((b.content || '').length <= 2000); const x = { id: id(), type: 0, author: { id: '77', bot: true }, timestamp: new Date().toISOString(), ...b }; msgs(m[1]).push(x); return ok(x); }
  if (m = k.match(/^POST \/channels\/([\w-]+)\/messages\/bulk-delete$/)) { D.messages[m[1]] = msgs(m[1]).filter(x => !b.messages.includes(x.id)); return ok(); }
  if (m = k.match(/^(PATCH|DELETE) \/channels\/([\w-]+)\/messages\/(\w+)$/)) { const x = msgs(m[2]).find(x => x.id === m[3]); if (m[1] === 'PATCH') Object.assign(x, b); else D.messages[m[2]] = msgs(m[2]).filter(y => y !== x); return ok(x); }
  if (m = k.match(/^PUT \/channels\/([\w-]+)\/messages\/(\w+)\/reactions\/[^/]+\/@me$/)) { msgs(m[1]).find(x => x.id === m[2]).reactions = [{ me: true }]; return ok(); }
  if (m = k.match(/^GET \/channels\/[\w-]+\/messages\/\w+\/reactions\/[^/]+$/)) { const q = new URLSearchParams(query), all = D.entries || [], from = q.get('after') === '0' ? 0 : all.findIndex(u => u.id === q.get('after')) + 1; return ok(all.slice(from, from + 100)); }
  if (m = k.match(/^GET \/guilds\/1\/members\/(\w+)$/)) return D.members.has(m[1]) ? ok({}) : no(404, 'Unknown Member');
  if (m = k.match(/^PUT \/guilds\/1\/bans\/(\w+)$/)) { D.bans.push(m[1]); return ok(); }
  if (/^(DELETE|PATCH) \/guilds\/1\/(members|bans)\//.test(k)) return ok();
  if (m = k.match(/^PATCH \/webhooks\/77\/tok\/messages\/@original$/)) { assert.equal(o.headers.Authorization, undefined); D.answer = b.content; return ok({}); }
  return no(404, 'fake has no ' + k);
};

const kv = new Map();
const env = { DISCORD_TOKEN: 'x', STORE: { get: async k => kv.get(k) ?? null, put: async (k, v) => void kv.set(k, v) } };
async function call(i, { bad } = {}) {
  const body = JSON.stringify(i), t = '123', sig = await crypto.subtle.sign({ name: 'Ed25519' }, keys.privateKey, new TextEncoder().encode(t + body + (bad ? 'x' : '')));
  const jobs = []; D.answer = undefined;
  const r = await bot.fetch(new Request('https://bot.example/interactions', { method: 'POST', body, headers: { 'X-Signature-Ed25519': toHex(sig), 'X-Signature-Timestamp': t } }), env, { waitUntil: p => jobs.push(p) });
  await Promise.all(jobs);
  return r.status === 200 ? { ...await r.json(), answer: D.answer } : { status: r.status };
}
const as = (user, permissions, roles = []) => ({ user: { id: user, username: 'name' + user }, permissions, roles });
const cmd = (name, options, member = as('60', TEAM, ['21']), more = {}) => call({ type: 2, guild_id: '1', channel_id: 'c-welcome', token: 'tok', member, data: { name, options: Object.entries(options || {}).map(([name, value]) => ({ name, value })), ...more } });
const give = (sub, options, member = as('60', TEAM, ['21'])) => call({ type: 2, guild_id: '1', token: 'tok', member, data: { name: 'giveaway', options: [{ name: sub, type: 1, options: Object.entries(options).map(([name, value]) => ({ name, value })) }] } });
const tick = () => bot.scheduled({}, env);
const ready = async () => { fresh(); kv.clear(); const r = await bot.fetch(new Request('https://bot.example/'), env, {}); assert.equal(r.status, 200, await r.clone().text()); return r; };
const gift = () => msgs('c-giveaways')[0];
const expire = () => { gift().embeds[0].timestamp = new Date(Date.now() - 1000).toISOString(); };

test('setup builds what is missing and is safe to repeat', async () => {
  assert.match(await (await ready()).text(), /ready in Depths/);
  assert.equal(D.endpoint, 'https://bot.example/interactions');
  assert.equal(D.guild.system_channel_id, 'c-discord-notices'); assert.equal(D.guild.system_channel_flags & 1, 0);
  const deny = name => BigInt(D.channels.find(c => c.name === name).permission_overwrites[0].deny);
  for (const c of ['new-members', 'giveaways']) { assert.ok(deny(c) & 2048n); assert.ok(!(deny(c) & 1024n)); }
  kv.delete('just_ran'); await bot.fetch(new Request('https://bot.example/'), env, {});
  assert.equal(D.channels.filter(c => c.name === 'new-members').length, 1);
});
test('commands fit the limits of Discord', () => {
  const walk = c => { assert.match(c.name, /^[a-z_]{1,32}$/); assert.ok(c.description.length <= 100, c.description); let optional = false; for (const o of c.options || []) { assert.ok(!(o.required && optional), c.name + ': required options come first'); if (o.type !== 1 && !o.required) optional = true; walk(o); } };
  COMMANDS.forEach(walk);
  assert.equal(FINDS.reduce((a, f) => a + f[0], 0), 100); assert.match(dig(99.9), /Jelly King/);
});
test('requests that are not from Discord are refused', async () => {
  await ready(); assert.equal((await call({ type: 1 })).type, 1); assert.equal((await call({ type: 1 }, { bad: true })).status, 401);
  assert.equal((await bot.fetch(new Request('https://bot.example/interactions', { method: 'POST', body: '{}' }), env, {})).status, 401);
});
test('each new person is welcomed by name once, bots are not', async () => {
  await ready();
  msgs('c-discord-notices').push({ id: 'j1', type: 7, author: { id: '50' } }, { id: 'j2', type: 7, author: { id: '51' } }, { id: 'j3', type: 7, author: { id: '88', bot: true } }, { id: 'j4', type: 0, author: { id: '52' } });
  await tick(); await tick();
  const w = msgs('c-new-members'); assert.deepEqual(w.map(m => m.allowed_mentions.users[0]), ['50', '51']); assert.match(w[0].content, /Welcome to the server, <@50>/);
});
test('a giveaway runs from start to winners and a reroll', async () => {
  await ready();
  assert.match((await give('start', { prize: 'A gold hat', length: '60', winners: 2, ping: 'news' })).answer, /is open/);
  assert.deepEqual(gift().allowed_mentions, { roles: ['22'] }); assert.match(gift().embeds[0].footer.text, /^Open · 2 winners$/);
  D.entries = [{ id: '77', bot: true }, { id: '50' }, { id: '51' }, { id: '52' }, { id: '404' }];
  await tick(); assert.equal(msgs('c-giveaways').length, 1, 'not before its time');
  expire(); await tick(); await tick(); await tick();
  const [g, say] = msgs('c-giveaways'); assert.equal(msgs('c-giveaways').length, 2, 'announced once');
  const won = say.allowed_mentions.users; assert.equal(new Set(won).size, 2); assert.ok(won.every(x => ['50', '51', '52'].includes(x)));
  assert.match(g.embeds[0].footer.text, /^Ended/);
  const third = ['50', '51', '52'].find(x => !won.includes(x));
  assert.match((await give('reroll', { giveaway: g.id })).answer, new RegExp(third));
  assert.match((await give('reroll', { giveaway: g.id })).answer, /Nobody else/);
});
test('giveaways without entries, with many entries, cancelled, and the list while typing', async () => {
  await ready(); await give('start', { prize: 'X', length: '10' }); D.entries = [{ id: '77', bot: true }]; expire(); await tick(); assert.match(msgs('c-giveaways')[1].content, /without entries/);
  await ready(); await give('start', { prize: 'X', length: '10' }); D.entries = Array.from({ length: 250 }, (_, i) => ({ id: 'u' + i })); D.entries.forEach(u => D.members.add(u.id));
  assert.match((await give('end', { giveaway: gift().id })).answer, /announced/); assert.ok(D.calls.filter(c => c.k.includes('/reactions/') && c.k.startsWith('GET')).length === 3);
  await ready(); await give('start', { prize: 'Blue thing', length: '10' });
  const list = await call({ type: 4, guild_id: '1', member: as('60', TEAM), data: { name: 'giveaway', options: [{ name: 'end', options: [{ name: 'giveaway', value: 'blue', focused: true }] }] } });
  assert.equal(list.data.choices[0].value, gift().id);
  await give('cancel', { giveaway: gift().id }); expire(); await tick(); assert.equal(msgs('c-giveaways').length, 1);
});
test('normal members cannot use team commands, and moderators cannot ping everyone', async () => {
  await ready(); const plain = as('50', '2048');
  for (const c of ['ban', 'unban', 'kick', 'timeout', 'clear', 'announce', 'poll']) assert.match((await cmd(c, { user: '51' }, plain)).data.content, /permission/);
  assert.match((await give('start', { prize: 'X', length: '10' }, plain)).data.content, /permission/);
  assert.match((await give('start', { prize: 'X', length: '10', ping: 'everyone' }, as('60', '8192'))).data.content, /only the Owner/);
  assert.equal(msgs('c-giveaways').length, 0);
});
test('announcements ping only who was chosen', async () => {
  await ready(); const f = await cmd('announce', { ping: 'everyone' }); assert.equal(f.type, 9); assert.equal(f.data.custom_id, 'announce:everyone');
  const send = kind => call({ type: 5, guild_id: '1', token: 'tok', member: as('60', TEAM), data: { custom_id: 'announce:' + kind, components: [{ components: [{ value: '# Hi @everyone' }] }] } });
  await send('everyone'); await send('none'); const [a, b] = msgs('c-announcements');
  assert.deepEqual(a.allowed_mentions, { parse: ['everyone'] }); assert.match(a.content, /^# Hi/); assert.deepEqual(b.allowed_mentions, { parse: [] });
});
test('moderation respects ranks and writes to the team channel', async () => {
  await ready(); const t = roles => ({ resolved: { members: { 51: { roles } } } });
  assert.match((await cmd('ban', { user: '51', reason: 'spam' }, undefined, t([]))).answer, /banned/); assert.deepEqual(D.bans, ['51']); assert.match(msgs('c-team-chat')[0].content, /spam/);
  assert.match((await cmd('ban', { user: '51' }, undefined, t(['20']))).answer, /lower role/); assert.match((await cmd('ban', { user: '9' })).answer, /owner/); assert.match((await cmd('kick', { user: '60' })).answer, /yourself/);
  assert.match((await cmd('timeout', { user: '51', length: '60' }, undefined, t([]))).answer, /timed out/); assert.match((await cmd('kick', { user: '51' }, undefined, t([]))).answer, /kicked/); assert.match((await cmd('unban', { user_id: '123456789012345678' })).answer, /again/);
  assert.equal(D.bans.length, 1);
});
test('clear keeps pinned and old messages', async () => {
  await ready(); const now = new Date().toISOString(); msgs('c-welcome').push({ id: 'a', timestamp: '2020-01-01T00:00:00Z' }, { id: 'b', timestamp: now, pinned: true }, { id: 'c', timestamp: now }, { id: 'd', timestamp: now });
  assert.match((await cmd('clear', { count: 10 })).answer, /Deleted 2/); assert.deepEqual(msgs('c-welcome').map(m => m.id), ['a', 'b']);
});
test('commands for everyone, polls, and a busy Discord', async () => {
  await ready(); const p = as('50', '2048');
  for (const c of ['play', 'dig', 'tip', 'controls', 'help']) assert.equal((await cmd(c, {}, p)).type, 4);
  assert.doesNotMatch((await cmd('help', {}, p)).data.embeds[0].description, /ban/);
  assert.equal((await cmd('poll', { question: 'Q', answers: 'a, b' })).data.poll.answers.length, 2); assert.match((await cmd('poll', { question: 'Q', answers: 'a' })).data.content, /two to ten/);
  D.limit = 2; assert.match((await give('start', { prize: 'X', length: '10' })).answer, /is open/);
});
