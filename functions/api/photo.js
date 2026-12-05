// Public photo endpoint: serves a profile photo only while that profile is published (pub:<id> exists).
import { preflight } from './_lib.js';

export async function onRequestOptions({ request }) {
  return preflight(request);
}

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const id = (url.searchParams.get('id') || '').slice(0, 40);
  if (!id) return new Response('', { status: 404 });
  const pub = await env.REG.get('pub:' + id);
  if (!pub) return new Response('', { status: 404 });
  let card; try { card = JSON.parse(pub); } catch (e) { return new Response('', { status: 404 }); }
  if (!card.photo) return new Response('', { status: 404 });
  const raw = await env.REG.getWithMetadata('photo:' + id);
  const b64 = raw && raw.value;
  if (!b64) return new Response('', { status: 404 });
  const type = (raw.metadata && raw.metadata.type) || 'image/jpeg';
  const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  return new Response(bin, {
    headers: {
      'content-type': type,
      'cache-control': 'public, max-age=300',
      'x-content-type-options': 'nosniff',
      'content-disposition': 'inline; filename="profile.jpg"'
    }
  });
}
