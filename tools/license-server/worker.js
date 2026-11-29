/**
 * Interrogation Studio — license server (Cloudflare Worker)
 *
 * Ye optional hai. Default system OFFLINE chalta hai (RSA-signed keys + revoked.txt).
 * Server chahiye jab tum chahte ho ke:
 *   - key ko pehli activation par PC se bandhna ho (device binding) — offline bhi karta hai
 *   - key ko door se band karna ho bina repo update ke
 *   - activation count dekhna ho
 *
 * Deploy:
 *   npm i -g wrangler
 *   wrangler kv:namespace create LIC
 *   wrangler deploy license-server/worker.js --name iq-license
 *
 * Endpoints (POST, JSON):
 *   /activate  {key, device, host}  -> {ok:true, name} | {ok:false, error}
 *   /revoke    {admin, kid}         -> key band
 *   /list      {admin}              -> saari activations
 *
 * Bindings: env.LIC (KV namespace), env.ADMIN (secret admin token)
 */

const json = (o, s = 200) => new Response(JSON.stringify(o), {
  status: s, headers: { 'content-type': 'application/json' },
});

async function readKey(env, key) {
  return await env.LIC.get('key:' + key, 'json');
}

async function activate(env, body) {
  const { key, device, host } = body;
  if (!key || !device) return json({ ok: false, error: 'key aur device chahiye' }, 400);
  let rec = await readKey(env, key);
  if (!rec) return json({ ok: false, error: 'key nahi mili — owner se lo' }, 404);
  if (rec.revoked) return json({ ok: false, error: 'key band kar di gayi hai' }, 403);
  if (rec.exp && Date.now() > rec.exp) return json({ ok: false, error: 'key ki muddat khatam' }, 403);
  if (rec.device && rec.device !== device) {
    return json({ ok: false, error: 'ye key doosre PC par already active hai' }, 409);
  }
  rec.device = device;
  rec.host = host || '';
  rec.activated_at = rec.activated_at || Date.now();
  rec.last_seen = Date.now();
  await env.LIC.put('key:' + key, JSON.stringify(rec));
  return json({ ok: true, name: rec.name || '' });
}

async function revoke(env, body) {
  if (body.admin !== env.ADMIN) return json({ ok: false }, 403);
  const rec = await readKey(env, body.key || '');
  if (!rec) return json({ ok: false, error: 'not found' }, 404);
  rec.revoked = true;
  await env.LIC.put('key:' + body.key, JSON.stringify(rec));
  return json({ ok: true });
}

async function list(env, body) {
  if (body.admin !== env.ADMIN) return json({ ok: false }, 403);
  const out = [];
  let cursor;
  do {
    const r = await env.LIC.list({ cursor });
    for (const k of r.keys) {
      const rec = await env.LIC.get(k.name, 'json');
      out.push({ key: k.name.replace('key:', ''), ...rec });
    }
    cursor = r.cursor;
  } while (cursor);
  return json({ ok: true, keys: out });
}

export default {
  async fetch(req, env) {
    if (req.method !== 'POST') return json({ ok: false, error: 'POST only' }, 405);
    let body = {};
    try { body = await req.json(); } catch { /* ignore */ }
    const p = new URL(req.url).pathname.replace(/\/+$/, '');
    if (p === '/activate') return activate(env, body);
    if (p === '/revoke') return revoke(env, body);
    if (p === '/list') return list(env, body);
    return json({ ok: false, error: 'unknown endpoint' }, 404);
  },
};
