import { record } from './record.mjs';
export default class Anthropic {
  constructor(o) { this.messages = { create: async (args) => { record('anthropic', { model: args?.model, max_tokens: args?.max_tokens }); return { content: [{ type: 'text', text: globalThis.__anthropicText || '{"caption":"stub"}' }], usage: {} }; } }; }
}
