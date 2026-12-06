const p = new Proxy(function () {}, { get: (_, k) => (k === 'then' ? undefined : p), apply: () => p, construct: () => p });
export default p;
