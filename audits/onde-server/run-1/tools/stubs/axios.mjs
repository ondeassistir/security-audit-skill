import { record } from './record.mjs';
const resp = (cfg) => {
  record('axios', cfg);
  const r = globalThis.__axiosResult ? globalThis.__axiosResult(cfg) : null;
  return Promise.resolve(r || { status: 200, data: { response: [], results: 0 }, headers: {} });
};
function axios(cfg, c2) { return typeof cfg === 'string' ? resp({ method: 'get', url: cfg, ...(c2 || {}) }) : resp(cfg); }
for (const m of ['get', 'delete', 'head', 'options']) axios[m] = (url, cfg = {}) => resp({ method: m, url, ...cfg });
for (const m of ['post', 'put', 'patch']) axios[m] = (url, data, cfg = {}) => resp({ method: m, url, data, ...cfg });
axios.create = () => axios;
axios.isAxiosError = () => false;
export default axios;
