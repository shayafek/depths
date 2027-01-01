// Giveaways. The message itself holds the state: the footer says if it is open, the timestamp says when it ends,
// and the 🎉 reactions are the entries. So nothing is lost if the bot is down for a while.
import { api } from './discord.js';
import { GOLD, GREY } from './game.js';
const PARTY = encodeURIComponent('🎉');

const state = m => m.embeds?.[0]?.footer?.text?.match(/^(Open|Ended|Cancelled) · (\d+) winners?$/);
export const isOpen = m => state(m)?.[1] === 'Open';
export const isEnded = m => state(m)?.[1] === 'Ended';
const footer = (s, n) => ({ text: `${s} · ${n} winner${n === 1 ? '' : 's'}` });
const link = (cfg, m) => `https://discord.com/channels/${cfg.guild}/${cfg.giveaways}/${m.id}`;

export const list = async (env, cfg) => (await api(env, 'GET', `/channels/${cfg.giveaways}/messages?limit=100`)).filter(m => m.author.id === cfg.me && state(m));

export async function start(env, cfg, { prize, minutes, winners, details, ping, host }, now = Date.now()) {
  const end = now + minutes * 60000, t = Math.floor(end / 1000);
  const m = await api(env, 'POST', `/channels/${cfg.giveaways}/messages`, {
    ...ping,
    embeds: [{
      title: '🎉 ' + prize, color: GOLD,
      description: [details, `React with 🎉 to join.`, `**Ends:** <t:${t}:R> (<t:${t}:f>)`, `**Host:** <@${host}>`].filter(Boolean).join('\n\n'),
      footer: footer('Open', winners), timestamp: new Date(end).toISOString(),
    }],
  });
  await api(env, 'PUT', `/channels/${cfg.giveaways}/messages/${m.id}/reactions/${PARTY}/@me`);
  return link(cfg, m);
}

// Everyone who reacted, without bots. Up to 3,000 people.
async function entries(env, cfg, m) {
  const all = []; let after = '0';
  for (let page = 0; page < 30; page++) {
    const part = await api(env, 'GET', `/channels/${cfg.giveaways}/messages/${m.id}/reactions/${PARTY}?limit=100&after=${after}`);
    all.push(...part.filter(u => !u.bot).map(u => u.id));
    if (part.length < 100) break;
    after = part[part.length - 1].id;
  }
  return all;
}
function random(n) { // a fair whole number from 0 to n - 1
  const limit = Math.floor(2 ** 32 / n) * n, a = new Uint32Array(1);
  do crypto.getRandomValues(a); while (a[0] >= limit);
  return a[0] % n;
}
async function draw(env, cfg, m, count, not = []) {
  const pool = (await entries(env, cfg, m)).filter(id => !not.includes(id)), won = [];
  let checks = 0;
  while (won.length < count && pool.length && checks++ < count + 10) {
    const id = pool.splice(random(pool.length), 1)[0];
    try { await api(env, 'GET', `/guilds/${cfg.guild}/members/${id}`); won.push(id); } // someone who left can't win
    catch (e) { if (e.status !== 404) throw e; }
  }
  return won;
}
const names = ids => ids.map(id => `<@${id}>`).join(', ');
const edit = (env, cfg, m, change) => api(env, 'PATCH', `/channels/${cfg.giveaways}/messages/${m.id}`, { embeds: [{ ...clean(m.embeds[0]), ...change }] });
const clean = ({ title, description, color, footer, timestamp }) => ({ title, description, color, footer, timestamp });
const say = (env, cfg, m, content, users) => api(env, 'POST', `/channels/${cfg.giveaways}/messages`, { content, allowed_mentions: { users }, message_reference: { message_id: m.id, fail_if_not_exists: false } });

export async function finish(env, cfg, m, now = Date.now()) {
  const n = Number(state(m)[2]), won = await draw(env, cfg, m, n), prize = m.embeds[0].title.replace(/^🎉 /, '');
  const rest = m.embeds[0].description.replace(/React with 🎉 to join\.\n\n/, '').replace(/\*\*Ends:\*\*.*/, `**Ended:** <t:${Math.floor(now / 1000)}:f>`);
  // The message is closed first, so a second run can never draw again.
  await edit(env, cfg, m, { color: GREY, footer: footer('Ended', n), timestamp: new Date(now).toISOString(), description: `${rest}\n\n**Won by:** ${won.length ? names(won) : 'nobody, there were no entries'}` });
  await say(env, cfg, m, won.length ? `🎉 Congratulations ${names(won)}! You won **${prize}**!` : `The giveaway for **${prize}** ended without entries.`, won);
  return won;
}
export async function reroll(env, cfg, m) {
  const before = [...(m.embeds[0].description.split('**Won by:**')[1] || '').matchAll(/<@(\d+)>/g)].map(x => x[1]);
  const [won] = await draw(env, cfg, m, 1, before);
  if (!won) return null;
  await edit(env, cfg, m, { description: m.embeds[0].description.replace('nobody, there were no entries', '').trimEnd() + (before.length ? ', ' : ' ') + `<@${won}>` });
  await say(env, cfg, m, `🎉 New winner: <@${won}>! You won **${m.embeds[0].title.replace(/^🎉 /, '')}**!`, [won]);
  return won;
}
export const cancel = (env, cfg, m) => edit(env, cfg, m, { color: GREY, footer: footer('Cancelled', Number(state(m)[2])), description: 'This giveaway was cancelled.' });
