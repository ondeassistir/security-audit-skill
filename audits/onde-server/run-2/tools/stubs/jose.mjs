// HARNESS STAND-IN for jose: HS256 only, implemented with node:crypto. Not the real library.
import crypto from 'node:crypto';
const b64u = (b) => Buffer.from(b).toString('base64url');
export class SignJWT {
  constructor(p) { this.p = { ...p }; this.h = {}; }
  setProtectedHeader(h) { this.h = h; return this; }
  setIssuedAt(t) { this.p.iat = t ?? Math.floor(Date.now() / 1000); return this; }
  setExpirationTime(t) { const now = Math.floor(Date.now() / 1000); this.p.exp = typeof t === 'number' ? t : now + parseDur(t); return this; }
  setAudience(a) { this.p.aud = a; return this; } setIssuer(i) { this.p.iss = i; return this; }
  setSubject(s) { this.p.sub = s; return this; } setJti(j) { this.p.jti = j; return this; } setNotBefore(n) { this.p.nbf = n; return this; }
  async sign(key) { const h = b64u(JSON.stringify(this.h)); const p = b64u(JSON.stringify(this.p)); const s = crypto.createHmac('sha256', Buffer.from(key)).update(`${h}.${p}`).digest('base64url'); return `${h}.${p}.${s}`; }
}
function parseDur(t) { const m = String(t).match(/^(\d+)\s*([smhd])/); if (!m) return 3600; return +m[1] * { s: 1, m: 60, h: 3600, d: 86400 }[m[2]]; }
export async function jwtVerify(token, key, opts = {}) {
  if (typeof key === 'function') throw Object.assign(new Error('remote JWKS unavailable in sandbox'), { code: 'ERR_JWKS_STUB' });
  const [h, p, s] = String(token).split('.');
  const header = JSON.parse(Buffer.from(h, 'base64url')); const payload = JSON.parse(Buffer.from(p, 'base64url'));
  if (opts.algorithms && !opts.algorithms.includes(header.alg)) throw Object.assign(new Error('alg'), { code: 'ERR_JOSE_ALG_NOT_ALLOWED' });
  const exp = crypto.createHmac('sha256', Buffer.from(key)).update(`${h}.${p}`).digest();
  const got = Buffer.from(s || '', 'base64url');
  if (got.length !== exp.length || !crypto.timingSafeEqual(got, exp)) throw Object.assign(new Error('sig'), { code: 'ERR_JWS_SIGNATURE_VERIFICATION_FAILED' });
  const now = Math.floor(Date.now() / 1000);
  if (payload.exp !== undefined && payload.exp <= now) throw Object.assign(new Error('exp'), { code: 'ERR_JWT_EXPIRED' });
  if (opts.audience) { const a = [].concat(payload.aud); if (![].concat(opts.audience).some((x) => a.includes(x))) throw Object.assign(new Error('aud'), { code: 'ERR_JWT_CLAIM_VALIDATION_FAILED' }); }
  if (opts.issuer && ![].concat(opts.issuer).includes(payload.iss)) throw Object.assign(new Error('iss'), { code: 'ERR_JWT_CLAIM_VALIDATION_FAILED' });
  return { payload, protectedHeader: header };
}
export function createRemoteJWKSet() { return async () => { throw new Error('remote JWKS unavailable in sandbox'); }; }
export function decodeJwt(t) { return JSON.parse(Buffer.from(String(t).split('.')[1], 'base64url')); }
export default { SignJWT, jwtVerify, createRemoteJWKSet, decodeJwt };
