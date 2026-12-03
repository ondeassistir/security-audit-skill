// Minimal Express stand-in for sandboxed harnesses (parent-owned, trusted).
// Records apps/routers and dispatches requests through the REAL middleware and
// route handlers registered by target code. No sockets are opened.
const passthrough = () => (req, res, next) => next();

function compile(path, end) {
  if (path === '/' && !end) return { re: /^/, keys: [] };
  const keys = [];
  const src = path
    .replace(/\/$/, '')
    .replace(/[.+?^${}()|[\]\\]/g, (m) => (m === '(' || m === ')' ? m : '\\' + m))
    .replace(/\/:(\w+)(\([^)]*\))?(\?)?/g, (_, k, pat, opt) => {
      keys.push(k);
      return opt ? `(?:/(${pat ? pat.slice(1, -1) : '[^/]+'}))?` : `/(${pat ? pat.slice(1, -1) : '[^/]+'})`;
    })
    .replace(/\*/g, '(.*)');
  return { re: new RegExp('^' + src + (end ? '/?$' : '(?=/|$)'), 'i'), keys };
}

function makeRouter() {
  const stack = [];
  const r = function (req, res, next) { return r.handle(req, res, next); };
  r.__isRouter = true;
  r.stack = stack;
  r.use = (...args) => {
    let path = '/';
    if (typeof args[0] === 'string' || args[0] instanceof RegExp) path = args.shift();
    for (const h of args.flat()) stack.push({ kind: 'use', path, ...compile(path, false), handler: h });
    return r;
  };
  for (const m of ['get', 'post', 'put', 'patch', 'delete', 'all', 'options', 'head']) {
    r[m] = (path, ...handlers) => {
      stack.push({ kind: 'route', method: m.toUpperCase(), path, ...compile(path, true), handlers: handlers.flat() });
      return r;
    };
  }
  r.route = (path) => {
    const o = {};
    for (const m of ['get', 'post', 'put', 'patch', 'delete', 'all']) o[m] = (...h) => { r[m](path, ...h); return o; };
    return o;
  };
  r.param = () => r;
  r.handle = async (req, res, outerNext) => {
    const basePath = req.__path;
    let i = 0;
    const next = async (err) => {
      if (res.__done) return;
      if (i >= stack.length) { req.__path = basePath; return outerNext && outerNext(err); }
      const layer = stack[i++];
      const p = req.__path || '/';
      const m = p.match(layer.re);
      if (!m) return next(err);
      const params = {};
      layer.keys.forEach((k, idx) => { if (m[idx + 1] !== undefined) params[k] = decodeURIComponent(m[idx + 1]); });
      if (layer.kind === 'use') {
        const h = layer.handler;
        if (err && h.length !== 4) return next(err);
        if (!err && h.length === 4) return next();
        const consumed = layer.path === '/' ? '' : m[0];
        const saved = req.__path;
        req.__path = p.slice(consumed.length) || '/';
        req.params = { ...req.params, ...params };
        try {
          if (err) await h(err, req, res, (e) => { req.__path = saved; return next(e); });
          else await h(req, res, (e) => { req.__path = saved; return next(e); });
        } catch (e) { req.__path = saved; return next(e); }
        return;
      }
      if (layer.method !== 'ALL' && layer.method !== req.method) return next(err);
      if (err) return next(err);
      req.params = { ...req.params, ...params };
      let j = 0;
      const nextHandler = async (e) => {
        if (e) return next(e);
        if (res.__done) return;
        const h = layer.handlers[j++];
        if (!h) return next();
        try { await h(req, res, nextHandler); } catch (ex) { return next(ex); }
      };
      return nextHandler();
    };
    return next();
  };
  return r;
}

function makeRes() {
  const res = {
    statusCode: 200, headers: {}, body: undefined, __done: false,
    status(c) { this.statusCode = c; return this; },
    set(k, v) { if (typeof k === 'object') Object.assign(this.headers, k); else this.headers[String(k).toLowerCase()] = v; return this; },
    setHeader(k, v) { this.headers[String(k).toLowerCase()] = v; return this; },
    header(k, v) { return this.set(k, v); },
    get(k) { return this.headers[String(k).toLowerCase()]; },
    getHeader(k) { return this.headers[String(k).toLowerCase()]; },
    type(t) { this.headers['content-type'] = t; return this; },
    json(b) { this.body = b; this.__done = true; return this; },
    send(b) { this.body = b; this.__done = true; return this; },
    end(b) { if (b !== undefined) this.body = b; this.__done = true; return this; },
    sendStatus(c) { this.statusCode = c; this.__done = true; return this; },
    redirect(a, b) { if (b !== undefined) { this.statusCode = a; this.headers.location = b; } else { this.statusCode = 302; this.headers.location = a; } this.__done = true; return this; },
    sendFile(p) { this.body = { __sendFile: p }; this.__done = true; return this; },
    write(c) { this.body = (this.body || '') + c; return true; },
    on() { return this; }, once() { return this; },
    get headersSent() { return this.__done; },
  };
  return res;
}

function makeApp() {
  const router = makeRouter();
  const app = function (req, res, next) { return router.handle(req, res, next); };
  Object.assign(app, {
    use: (...a) => { router.use(...a); return app; },
    set: () => app, enable: () => app, disable: () => app,
    listen: (...a) => { globalThis.__listenCalls = (globalThis.__listenCalls || []).concat([a.filter((x) => typeof x !== 'function')]); return { close() {} }; },
    router,
    async dispatch(method, url, { headers = {}, body, ip = '203.0.113.7' } = {}) {
      const u = new URL(url, 'http://harness.local');
      const lower = Object.fromEntries(Object.entries(headers).map(([k, v]) => [k.toLowerCase(), v]));
      const req = {
        method: method.toUpperCase(), url: u.pathname + u.search, originalUrl: u.pathname + u.search,
        path: u.pathname, baseUrl: '', __path: u.pathname, headers: lower, body: body ?? {},
        query: Object.fromEntries(u.searchParams), params: {}, ip,
        get(k) { return lower[String(k).toLowerCase()]; }, header(k) { return lower[String(k).toLowerCase()]; },
        on() { return this; },
      };
      const res = makeRes();
      let fellThrough = false;
      await router.handle(req, res, (err) => { fellThrough = true; if (err) { res.statusCode = 500; res.body = { __unhandledError: String(err && err.message || err) }; } else { res.statusCode = 404; res.body = { __notFound: true }; } });
      // allow pending microtasks/timers in handlers to settle
      for (let k = 0; k < 20 && !res.__done && !fellThrough; k++) await new Promise((r) => setTimeout(r, 5));
      return { status: res.statusCode, headers: res.headers, body: res.body, req };
    },
  });
  for (const m of ['get', 'post', 'put', 'patch', 'delete', 'all']) app[m] = (...a) => { router[m](...a); return app; };
  (globalThis.__expressApps ||= []).push(app);
  return app;
}

function express() { return makeApp(); }
express.Router = () => makeRouter();
express.json = passthrough; express.raw = passthrough; express.text = passthrough;
express.urlencoded = passthrough; express.static = passthrough;
export default express;
export const Router = express.Router;
export const json = passthrough;
