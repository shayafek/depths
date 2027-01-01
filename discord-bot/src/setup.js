// Runs when the bot's own web page is opened. Safe to run again.
import { api, PERM, bits } from './discord.js';
import { COMMANDS } from './commands.js';
import { ICON } from './icon.js';

export async function setup(env, origin) {
  const app = await api(env, 'GET', '/applications/@me');
  await env.STORE.put('verify_key', app.verify_key);
  const servers = await api(env, 'GET', '/users/@me/guilds');
  const found = servers.find(g => g.name === 'Depths') || servers[0];
  if (!found) throw new Error('The bot is not in a server yet.');
  const G = '/guilds/' + found.id, guild = await api(env, 'GET', G), me = await api(env, 'GET', '/users/@me');
  const channels = await api(env, 'GET', G + '/channels');
  const named = n => channels.find(c => c.name === n && c.type !== 4);
  const need = n => { const c = named(n); if (!c) throw new Error(`The channel "${n}" is missing.`); return c; };
  const role = n => guild.roles.find(r => r.name === n)?.id;

  // Everyone reads, the team writes.
  const readOnly = writers => [
    { id: guild.id, type: 0, allow: bits(PERM.VIEW, PERM.REACT), deny: bits(PERM.SEND, 35, 36, 38) },
    ...writers.map(role).filter(Boolean).map(id => ({ id, type: 0, allow: bits(PERM.SEND), deny: '0' })),
  ];
  const team = ['Owner', 'Admin', 'Developer', 'Moderator'];
  let hello = named('new-members');
  if (!hello) {
    const near = need('welcome');
    hello = await api(env, 'POST', G + '/channels', { name: 'new-members', type: 0, parent_id: near.parent_id, position: (near.position ?? 0) + 1, topic: 'Say hi to everyone who joins', permission_overwrites: readOnly(team) });
  }
  const gifts = need('giveaways');
  if (gifts.permission_overwrites?.some(o => o.id === guild.id && BigInt(o.deny) & (1n << BigInt(PERM.VIEW)))) await api(env, 'PATCH', '/channels/' + gifts.id, { permission_overwrites: readOnly(team) });

  // Discord writes its own short line for each person who joins. It goes to a team channel, and the bot turns it into a real welcome.
  const notices = need('discord-notices');
  await api(env, 'PATCH', G, { system_channel_id: notices.id, system_channel_flags: (guild.system_channel_flags & ~1) | 8 });
  await api(env, 'PUT', `/applications/${app.id}${G}/commands`, COMMANDS);
  if (!me.avatar) await api(env, 'PATCH', '/users/@me', { avatar: ICON }).catch(() => {});

  await env.STORE.put('config', JSON.stringify({ app: app.id, me: me.id, guild: guild.id, notices: notices.id, hello: hello.id, giveaways: gifts.id, announcements: need('announcements').id, team: need('team-chat').id, news: role('News Pings') || null }));
  // Last, because Discord calls the address at once to check it.
  await api(env, 'PATCH', '/applications/@me', { interactions_endpoint_url: origin + '/interactions' });
  return guild.name;
}
