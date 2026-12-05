'use strict';

(() => {
  const examples = /* EXAMPLES */ [];
  const drafts = new Map();
  const intake = new Map();
  const samples = new Map();
  let nextId = 1;
  let translations = {};

  function localize(draft) {
    const sample = samples.get(draft.id);
    if (!sample) return {...draft};
    return {
      ...draft,
      title: translations[sample.titleKey] ?? draft.title,
      body: translations[sample.bodyKey] ?? draft.body,
    };
  }

  function list() {
    return Array.from(drafts.values(), localize).reverse();
  }

  function setLanguage(labels) {
    translations = labels;
    return list();
  }

  function requiredText(value, limit) {
    if (typeof value !== 'string' || value.length > limit || !value.trim()) {
      throw new Error('invalid_draft');
    }
    return value.trim();
  }

  function sourceKey(source) {
    if (!source) return '';
    if (!/^https?:\/\//i.test(source) || /[\s\\]/u.test(source)) throw new Error('invalid_draft');
    let url;
    try {
      url = new URL(source);
    } catch {
      throw new Error('invalid_draft');
    }
    if (url.username || url.password) throw new Error('invalid_draft');
    return url.href;
  }

  function add(data) {
    const title = requiredText(data.title, 300);
    const body = requiredText(data.body, 20_000);
    if (typeof data.source_url !== 'string' || data.source_url.length > 2048) {
      throw new Error('invalid_draft');
    }
    const source_url = data.source_url.trim();
    const normalized = [title, body].map(value => value.normalize('NFC').replace(/\s+/gu, ' '));
    const key = JSON.stringify([sourceKey(source_url), ...normalized]);
    const existing = intake.get(key);
    if (existing !== undefined) return {draft: localize(drafts.get(existing)), duplicate: true};

    const id = nextId++;
    const draft = {id, title, source_url, body, status: 'draft', revision: '1'};
    drafts.set(id, draft);
    intake.set(key, id);
    return {draft: {...draft}, duplicate: false};
  }

  function review(id, data) {
    const current = drafts.get(id);
    if (!current) throw new Error('not_found');
    if (data.revision !== current.revision) throw new Error('invalid_draft');

    const {action} = data;
    const editable = current.status === 'draft' || current.status === 'returned';
    if (!(editable && ['save', 'approve', 'return'].includes(action)) &&
        !(current.status === 'approved' && action === 'return')) {
      throw new Error('invalid_draft');
    }
    let body = requiredText(data.body, 20_000);
    let {title} = current;
    const sample = samples.get(id);
    if (sample) {
      const displayed = localize(current);
      if (body !== displayed.body || action !== 'return') {
        title = displayed.title;
        samples.delete(id);
      } else {
        body = current.body;
      }
    }
    const status = {approve: 'approved', return: 'returned'}[action] ?? current.status;
    const revision = String(Number(current.revision) + 1);
    const draft = {...current, title, status, body, revision};
    drafts.set(id, draft);
    return {draft: localize(draft)};
  }

  async function request(path, data) {
    const url = new URL(path, location.origin);
    const queue = url.searchParams.get('queue');
    if (url.origin !== location.origin || (queue !== null && queue !== 'demo')) {
      throw new Error('not_found');
    }
    if (url.pathname === '/api/drafts') {
      if (data !== undefined) return add(data);
      return {
        drafts: list(),
        token: '', queue: 'demo', can_switch: false, can_exit: false,
        settings: {provider: 'manual'},
      };
    }
    const match = /^\/api\/drafts\/([1-9]\d*)\/review$/.exec(url.pathname);
    if (match && data !== undefined) return review(Number(match[1]), data);
    throw new Error('not_found');
  }

  for (const example of examples) {
    const {draft} = add(example);
    samples.set(draft.id, {titleKey: example.titleKey, bodyKey: example.bodyKey});
  }
  window.channelNewsroomPreview = Object.freeze({
    request,
    setLanguage,
    downloadUrl: 'https://github.com/DavidVoitenko/channel-newsroom/releases/latest',
  });
})();
