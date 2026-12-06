// Resolve hooks: map third-party bare specifiers to harness stand-ins. Built-ins and relative paths pass through.
const here = new URL('./', import.meta.url);
const MAP = {
  'express': 'express.mjs', '@supabase/supabase-js': 'supabase.mjs', 'axios': 'axios.mjs',
  'dotenv/config': 'dotenv-config.mjs', 'dotenv': 'dotenv.mjs', 'cors': 'cors.mjs',
  'firebase-admin': 'firebase-admin.mjs', '@anthropic-ai/sdk': 'anthropic.mjs',
  '@aws-sdk/client-s3': 's3.mjs', 'jose': 'jose.mjs', 'ffmpeg-static': 'ffmpeg-static.mjs', 'minimist': 'minimist.mjs',
};
export async function resolve(specifier, context, next) {
  if (MAP[specifier]) return { url: new URL(MAP[specifier], here).href, shortCircuit: true };
  try { return await next(specifier, context); }
  catch (e) {
    if (!specifier.startsWith('.') && !specifier.startsWith('/') && !specifier.startsWith('node:') && !specifier.startsWith('file:'))
      return { url: new URL('generic.mjs', here).href, shortCircuit: true };
    throw e;
  }
}
