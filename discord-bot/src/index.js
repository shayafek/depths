// Depths Bot: welcomes, giveaways, moderation and a few commands about the game.
// Runs on Cloudflare Workers. Discord calls it for each command, and a timer runs it once a minute.
import { api, can, PERM, publicKey, signed } from './discord.js';
import * as gifts from './giveaways.js';
import { GAME, GOLD, GREEN, BLUE, WELCOMES, TIPS, pick, dig } from './game.js';
import { setup } from './setup.js';

const json = o => new Response(JSON.stringify(o), { headers: { 'Content-Type': 'application/json' } });
const reply = (data, secret) => json({ type: 4, data: { allowed_mentions: { parse: [] }, ...(typeof data === 'string' ? { content: data } : data), flags: secret ? 64 : 0 } });
const secret = text => reply(text, true);
const config = async env => JSON.parse(await env.STORE.get('config') || 'null');

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/interactions' && request.method === 'POST') {
      const body = await request.text();
      if (!await signed(request, body, await publicKey(env))) return new Response('bad signature', { status: 401 });
      const i = JSON.parse(body);
      if (i.type === 1) return json({ type: 1 });
      try { return await handle(i, env, ctx); }
      catch (e) { console.error(e.where, e.message); return secret('That did not work: ' + e.message); }
    }
    if (url.pathname === '/' && request.method === 'GET') return page(env, url);
    return new Response('Not found', { status: 404 });
  },
  async scheduled(event, env) {
    const cfg = await config(env); if (!cfg) return;
    const done = await Promise.allSettled([welcome(env, cfg), closeGiveaways(env, cfg)]);
    for (const d of done) if (d.status === 'rejected') console.error(d.reason.where, d.reason.message);
  },
};

async function page(env, url) {
  let text, ok = true;
  if (!env.DISCORD_TOKEN) { ok = false; text = 'The bot token is missing. Add DISCORD_TOKEN as a secret in Cloudflare.'; }
  // Anyone can open this page, so it sets things up at most once a minute.
  else if (await env.STORE.get('just_ran')) text = 'The bot is running. It was set up a moment ago.';
  else try {
    const name = await setup(env, url.origin);
    await env.STORE.put('just_ran', '1', { expirationTtl: 60 });
    text = `The bot is ready in ${name}. Go to Discord and type /help`;
  } catch (e) { console.error(e.where, e.message); ok = false; text = e.status === 401 ? 'Discord did not accept the token. Press Reset Token in Discord, copy the new one and replace DISCORD_TOKEN in Cloudflare.' : 'Setup stopped: ' + e.message; }
  const safe = text.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
  return new Response(`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex"><title>Depths Bot</title><body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#1d1a24;color:#fff;font:22px system-ui"><main style="max-width:34rem;padding:2rem;text-align:center"><p style="font-size:64px;margin:0">${ok ? '⛏️' : '⚠️'}</p><p>${safe}</p></main>`, { status: ok ? 200 : 500, headers: { 'Content-Type': 'text/html; charset=utf-8' } });
}

// --- once a minute ---
export async function welcome(env, cfg) {
  const messages = await api(env, 'GET', `/channels/${cfg.notices}/messages?limit=100`);
  const fresh = messages.filter(m => m.type === 7 && !m.author.bot && !m.reactions?.some(r => r.me)).reverse().slice(0, 10);
  for (const m of fresh) {
    const mark = `/channels/${cfg.notices}/messages/${m.id}/reactions/${encodeURIComponent('👋')}/@me`;
    await api(env, 'PUT', mark); // marked first, so nobody is welcomed twice
    const u = m.author;
    try {
      await api(env, 'POST', `/channels/${cfg.hello}/messages`, {
        content: `**Welcome to the server, <@${u.id}>!** ⛏️`, allowed_mentions: { users: [u.id] },
        embeds: [{ color: GOLD, description: `${pick(WELCOMES)}\n\n**[Play Depths](${GAME})**, free in your browser.`, ...(u.avatar ? { thumbnail: { url: `https://cdn.discordapp.com/avatars/${u.id}/${u.avatar}.png?size=128` } } : {}) }],
      });
    } catch (e) { await api(env, 'DELETE', mark).catch(() => {}); throw e; }
  }
}
export async function closeGiveaways(env, cfg, now = Date.now()) {
  const due = (await gifts.list(env, cfg)).find(m => gifts.isOpen(m) && Date.parse(m.embeds[0].timestamp) <= now);
  if (due) await gifts.finish(env, cfg, due, now); // one a minute, to stay inside the free plan
}

// --- commands ---
const NEEDS = { giveaway: PERM.MANAGE_MESSAGES, announce: PERM.MANAGE_GUILD, poll: PERM.MANAGE_MESSAGES, ban: PERM.BAN, unban: PERM.BAN, kick: PERM.KICK, timeout: PERM.TIMEOUT, clear: PERM.MANAGE_MESSAGES };
const values = (list = []) => Object.fromEntries(list.map(o => [o.name, o.value]));

function pingFor(cfg, kind, permissions) {
  if (kind === 'everyone') {
    if (!can(permissions, PERM.MANAGE_GUILD)) throw new Error('only the Owner and Admins can ping everyone.');
    return { content: '@everyone', allowed_mentions: { parse: ['everyone'] } };
  }
  if (kind === 'news') {
    if (!cfg.news) throw new Error('the News Pings role is missing.');
    return { content: `<@&${cfg.news}>`, allowed_mentions: { roles: [cfg.news] } };
  }
  return { content: '', allowed_mentions: { parse: [] } };
}

async function handle(i, env, ctx) {
  const name = i.type === 5 ? i.data.custom_id.split(':')[0] : i.data.name;
  if (!i.member || (NEEDS[name] && !can(i.member.permissions, NEEDS[name]))) return secret('You do not have permission for that.');
  const cfg = await config(env);
  if (!cfg || i.guild_id !== cfg.guild) return secret('The bot is not set up here.');
  const o = values(i.data.options), who = i.member.user;
  // Work that needs more than a moment: Discord shows "thinking", and the answer comes after.
  const later = work => {
    ctx.waitUntil((async () => {
      let text; try { text = await work(); } catch (e) { console.error(e.where, e.message); text = e.status === 403 ? 'Discord did not let me do that. My role must be above theirs.' : 'That did not work: ' + e.message; }
      await api(env, 'PATCH', `/webhooks/${cfg.app}/${i.token}/messages/@original`, { content: text, allowed_mentions: { parse: [] } }, { auth: false });
    })());
    return json({ type: 5, data: { flags: 64 } });
  };

  if (name === 'giveaway') {
    const sub = i.data.options[0], s = values(sub.options);
    if (i.type === 4) {
      const typed = String(s.giveaway || '').toLowerCase();
      const fits = (await gifts.list(env, cfg)).filter(m => (sub.name === 'reroll' ? gifts.isEnded(m) : gifts.isOpen(m)) && m.embeds[0].title.toLowerCase().includes(typed));
      return json({ type: 8, data: { choices: fits.slice(0, 25).map(m => ({ name: m.embeds[0].title.slice(0, 100), value: m.id })) } });
    }
    if (sub.name === 'start') {
      const ping = pingFor(cfg, s.ping, i.member.permissions);
      return later(async () => 'The giveaway is open: ' + await gifts.start(env, cfg, { prize: s.prize, minutes: Number(s.length), winners: s.winners || 1, details: s.details, ping, host: who.id }));
    }
    return later(async () => {
      const m = (await gifts.list(env, cfg)).find(x => x.id === s.giveaway);
      if (!m) return 'I could not find that giveaway. Pick one from the list that opens while you type.';
      if (sub.name === 'reroll') { if (!gifts.isEnded(m)) return 'That giveaway has not ended yet.'; const won = await gifts.reroll(env, cfg, m); return won ? `New winner: <@${won}>` : 'Nobody else joined that giveaway.'; }
      if (!gifts.isOpen(m)) return 'That giveaway is already closed.';
      if (sub.name === 'cancel') { await gifts.cancel(env, cfg, m); return 'The giveaway was cancelled.'; }
      const won = await gifts.finish(env, cfg, m); return won.length ? 'Done, the winners were announced.' : 'Done. There were no entries.';
    });
  }

  if (name === 'announce') {
    if (i.type === 2) {
      pingFor(cfg, o.ping, i.member.permissions);
      return json({ type: 9, data: { custom_id: 'announce:' + (o.ping || 'none'), title: 'New announcement', components: [{ type: 1, components: [{ type: 4, custom_id: 'text', label: 'Your message', style: 2, required: true, max_length: 1900, placeholder: '# A big title\nYour text. **Bold** and links work too.' }] }] } });
    }
    const ping = pingFor(cfg, i.data.custom_id.split(':')[1], i.member.permissions), text = i.data.components[0].components[0].value;
    return later(async () => {
      const m = await api(env, 'POST', `/channels/${cfg.announcements}/messages`, { content: [text, ping.content].filter(Boolean).join('\n\n'), allowed_mentions: ping.allowed_mentions });
      return `Sent: https://discord.com/channels/${cfg.guild}/${cfg.announcements}/${m.id}`;
    });
  }

  if (name === 'poll') {
    const answers = o.answers.split(',').map(x => x.trim()).filter(Boolean);
    if (answers.length < 2 || answers.length > 10) return secret('Write two to ten answers with a comma between them.');
    if (answers.some(a => a.length > 55)) return secret('Each answer can have up to 55 letters.');
    return reply({ poll: { question: { text: o.question }, answers: answers.map(text => ({ poll_media: { text } })), duration: (o.days || 1) * 24, allow_multiselect: false, layout_type: 1 } });
  }

  if (['ban', 'kick', 'timeout'].includes(name)) {
    const why = o.reason || 'No reason given', G = `/guilds/${cfg.guild}`, t = i.data.resolved?.members?.[o.user];
    return later(async () => {
      if (o.user === who.id) return 'You cannot do that to yourself.';
      if (o.user === cfg.me) return 'Nice try.';
      const guild = await api(env, 'GET', G), top = m => Math.max(0, ...m.roles.map(r => guild.roles.find(x => x.id === r)?.position ?? 0));
      if (o.user === guild.owner_id) return 'The owner of the server cannot be moderated.';
      if (who.id !== guild.owner_id && t && top(t) >= top(i.member)) return 'You can only do that to people with a lower role than yours.';
      if (!t && name !== 'ban') return 'That person is not in the server.';
      const reason = `${who.username}: ${why}`;
      let did;
      if (name === 'ban') { await api(env, 'PUT', `${G}/bans/${o.user}`, { delete_message_seconds: (o.delete_days || 0) * 86400 }, { reason }); did = 'banned'; }
      else if (name === 'kick') { await api(env, 'DELETE', `${G}/members/${o.user}`, undefined, { reason }); did = 'kicked'; }
      else {
        const m = Number(o.length);
        await api(env, 'PATCH', `${G}/members/${o.user}`, { communication_disabled_until: m ? new Date(Date.now() + m * 60000).toISOString() : null }, { reason });
        did = m ? `timed out until <t:${Math.floor(Date.now() / 1000) + m * 60}:f>` : 'allowed to write again';
      }
      await log(env, cfg, `<@${o.user}> was ${did} by <@${who.id}>. Reason: ${why}`);
      return `<@${o.user}> was ${did}.`;
    });
  }
  if (name === 'unban') {
    if (!/^\d{15,20}$/.test(o.user_id)) return secret('That is not a user ID. Find it in Server Settings, Bans.');
    return later(async () => {
      await api(env, 'DELETE', `/guilds/${cfg.guild}/bans/${o.user_id}`, undefined, { reason: who.username });
      await log(env, cfg, `<@${o.user_id}> was unbanned by <@${who.id}>.`); return 'They can join again.';
    });
  }
  if (name === 'clear') {
    const C = `/channels/${i.channel_id}/messages`;
    return later(async () => {
      const limit = Date.now() - 13.9 * 86400000; // Discord only deletes many at once when they are newer than two weeks
      const ids = (await api(env, 'GET', `${C}?limit=${o.count}`)).filter(m => !m.pinned && Date.parse(m.timestamp) > limit).map(m => m.id);
      if (!ids.length) return 'There is nothing new enough to delete here.';
      if (ids.length === 1) await api(env, 'DELETE', `${C}/${ids[0]}`); else await api(env, 'POST', C + '/bulk-delete', { messages: ids });
      await log(env, cfg, `<@${who.id}> deleted ${ids.length} message${ids.length === 1 ? '' : 's'} in <#${i.channel_id}>.`);
      return `Deleted ${ids.length}. Pinned and old messages stay.`;
    });
  }

  if (name === 'play') return reply({ embeds: [{ title: 'Play Depths', url: GAME, color: GOLD, description: `${GAME}\n\nFree, in your browser, on a computer with a keyboard and mouse.` }] });
  if (name === 'dig') return reply(`⛏️ <@${who.id}> dug a hole and found ${dig()}`);
  if (name === 'tip') return reply({ embeds: [{ color: GREEN, description: '💡 ' + pick(TIPS) }] });
  if (name === 'controls') return reply({ embeds: [{ title: 'Controls', color: BLUE, description: '`A` `D` move\n`W` or `Space` jump\nMouse button: mine, build and fight\n`E` use what is next to you\n`Tab` inventory\n`1` to `9` or the wheel: pick an item\n`Esc` pause' }] });
  if (name === 'help') {
    const mod = can(i.member.permissions, PERM.MANAGE_MESSAGES), boss = can(i.member.permissions, PERM.MANAGE_GUILD);
    return secret({ embeds: [{ title: 'Depths Bot', color: GOLD, description: ['**For everyone**\n`/play` the game · `/dig` try your luck · `/tip` · `/controls`',
      mod && '**For the team**\n`/giveaway start` `end` `reroll` `cancel`\n`/poll` ask the server\n`/ban` `/unban` `/kick` `/timeout` `/clear`', boss && '**For Owner and Admins**\n`/announce` write in announcements, with @everyone if you want'].filter(Boolean).join('\n\n') }] });
  }
  return secret('I do not know that command.');
}
const log = (env, cfg, text) => api(env, 'POST', `/channels/${cfg.team}/messages`, { content: '🛡️ ' + text, allowed_mentions: { parse: [] } }).catch(e => console.error(e.where, e.message));
