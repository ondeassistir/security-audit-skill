import { record } from './record.mjs';
const messaging = () => new Proxy({}, { get: (_, m) => async (...a) => { record('fcm', { m: String(m), args: JSON.parse(JSON.stringify(a)) }); return { successCount: 1, failureCount: 0, responses: [{ success: true }] }; } });
const admin = { apps: [], initializeApp(...a) { record('firebase.init', {}); this.apps.push({}); return { messaging }; }, credential: { cert: (x) => ({ cert: true }) }, messaging, app: () => ({}) };
export default admin;
