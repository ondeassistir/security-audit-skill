// Shared call recorder. Harnesses read globalThis.__calls.
globalThis.__calls ||= [];
export function record(kind, detail) { globalThis.__calls.push({ kind, ...detail }); }
// Harnesses may set globalThis.__supabaseResult = (call) => ({ data, error }) to shape results.
