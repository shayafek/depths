// Talking to Discord: requests with retries, and the check that a request really came from Discord.
export const PERM = { KICK: 1, BAN: 2, ADMIN: 3, MANAGE_GUILD: 5, REACT: 6, VIEW: 10, SEND: 11, MANAGE_MESSAGES: 13, EVERYONE: 17, TIMEOUT: 40 };
export const bits = (...n) => n.reduce((a, b) => a | (1n << BigInt(b)), 0n).toString();
export const can = (permissions, n) => { const p = BigInt(permissions || 0); return Boolean(p & (1n << 3n)) || Boolean(p & (1n << BigInt(n))); };

export async function api(env, method, path, body, { reason, auth = true } = {}) {
  const headers = { 'Content-Type': 'application/json', 'User-Agent': 'DiscordBot (https://playdepths.web.app, 1.0)' };
  if (auth) headers.Authorization = 'Bot ' + env.DISCORD_TOKEN.trim();
  if (reason) headers['X-Audit-Log-Reason'] = encodeURIComponent(reason.slice(0, 400));
  for (let tries = 1; ; tries++) {
    const r = await fetch((env.DISCORD_API || 'https://discord.com/api/v10') + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
    const text = await r.text();
    if (r.ok) return text ? JSON.parse(text) : null;
    let j = {}; try { j = JSON.parse(text); } catch {}
    const wait = r.status === 429 ? (j.retry_after ?? 1.5) * 1000 : r.status >= 500 ? 500 : -1;
    if (wait >= 0 && wait <= 5000 && tries < 4) { await new Promise(ok => setTimeout(ok, wait + 50)); continue; }
    const e = new Error(j.message || 'Discord answered ' + r.status); e.status = r.status; e.where = method + ' ' + path.split('?')[0].replace(/\/webhooks\/.*/, '/webhooks'); throw e;
  }
}

let keyMemo;
export async function publicKey(env) {
  return keyMemo ??= (await env.STORE.get('verify_key')) || (await api(env, 'GET', '/applications/@me')).verify_key;
}

const hex = s => Uint8Array.from(s.match(/../g) || [], x => parseInt(x, 16));
export async function signed(request, body, key) {
  const sig = request.headers.get('X-Signature-Ed25519'), time = request.headers.get('X-Signature-Timestamp');
  if (!/^[0-9a-f]{128}$/i.test(sig || '') || !time) return false;
  const k = await crypto.subtle.importKey('raw', hex(key), { name: 'Ed25519' }, false, ['verify']);
  return crypto.subtle.verify({ name: 'Ed25519' }, k, hex(sig), new TextEncoder().encode(time + body));
}
