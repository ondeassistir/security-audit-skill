import { record } from './record.mjs';
function builder(table, chain = []) {
  const target = function () {};
  const p = new Proxy(target, {
    get(_, prop) {
      if (prop === 'then') {
        const call = { table, chain };
        record('supabase', call);
        const r = globalThis.__supabaseResult ? globalThis.__supabaseResult(call) : null;
        const last = chain[chain.length - 1]?.m;
        const result = r || { data: (last === 'single' || last === 'maybeSingle') ? null : [], error: null, count: 0 };
        return (res, rej) => Promise.resolve(result).then(res, rej);
      }
      return (...args) => builder(table, chain.concat([{ m: String(prop), args: safe(args) }]));
    },
  });
  return p;
}
function safe(a) { try { return JSON.parse(JSON.stringify(a)); } catch { return String(a); } }
export function createClient(url, key) {
  return new Proxy({}, {
    get(_, prop) {
      if (prop === 'from') return (t) => builder(t);
      if (prop === 'rpc') return (fn, args) => builder(`rpc:${fn}`, [{ m: 'rpc', args: safe([args]) }]);
      if (prop === 'storage') return { from: (b) => builder(`storage:${b}`) };
      if (prop === 'auth') return new Proxy({}, { get: (_, m) => async (...a) => { record('supabase.auth', { m: String(m) }); return { data: { user: null }, error: { message: 'stub' } }; } });
      if (prop === 'channel') return () => ({ on() { return this; }, subscribe() { return this; } });
      return () => builder(String(prop));
    },
  });
}
export default { createClient };
