import { register } from 'node:module';
register('./hooks.mjs', import.meta.url);
// No real network inside the sandbox anyway; record any fetch attempt deterministically.
import { record } from './record.mjs';
globalThis.fetch = async (url, opts = {}) => {
  record('fetch', { url: String(url), method: opts.method || 'GET' });
  const r = globalThis.__fetchResult ? globalThis.__fetchResult(String(url), opts) : null;
  const body = r?.body ?? { response: [], result: [], success: true };
  return { ok: (r?.status ?? 200) < 400, status: r?.status ?? 200, statusText: 'stub', headers: new Map([['content-type', 'application/json']]),
    json: async () => body, text: async () => (typeof body === 'string' ? body : JSON.stringify(body)), arrayBuffer: async () => new ArrayBuffer(8) };
};
