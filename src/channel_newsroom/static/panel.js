'use strict';

const $ = selector => document.querySelector(selector);
const language = $('#language');
const languageKey = 'channel-newsroom-language';
const composer = $('#new-draft');
const fields = composer.elements;
const connectionForm = $('#settings');
const provider = $('#provider');
const draftList = $('#drafts');
const dialog = $('#confirmation');
const preview = window.channelNewsroomPreview;
const queues = new Map();
const secretFields = [
  {name: 'openai_key', input: $('#openai-key'), clear: $('#clear-openai')},
  {name: 'telegram_token', input: $('#telegram-token'), clear: $('#clear-telegram')},
];
let current;
let settings;
let settingsDirty = false;
let csrfToken;
let canExit = false;
let canSwitch = false;
let message = '';
let busy = false;
let confirmation;
let lastImport;

function chooseLanguage(appPreference) {
  const requested = new URLSearchParams(location.search).get('lang');
  let saved;
  try {
    if (!preview) saved = localStorage.getItem(languageKey);
  } catch {
    // Private browsing may disable storage.
  }
  const preferences = [requested, appPreference, saved, ...(navigator.languages || []), navigator.language];
  for (const value of preferences) {
    const code = value?.toLowerCase().split('-')[0];
    if (code === 'tl') return 'fil';
    if (Object.hasOwn(labels, code)) return code;
  }
  return 'en';
}

function t(key) {
  const dictionary = labels[language.value];
  return Object.hasOwn(dictionary, key) ? dictionary[key] : labels.en[key] || dictionary.error;
}

function translate() {
  if (preview) {
    const drafts = preview.setLanguage(labels[language.value]);
    if (current) current.drafts = new Map(drafts.map(draft => [draft.id, draft]));
  }
  document.documentElement.lang = language.value;
  for (const label of document.querySelectorAll('[data-label]')) {
    label.textContent = t(label.dataset.label);
  }
  provider.setAttribute('aria-label', t('provider'));
  $('.queue-switch').setAttribute('aria-label', t('queueLabel'));
  $('#status').textContent = message ? t(message) : '';
  render();
}

function notify(key, tone = 'success') {
  message = key;
  const status = $('#status');
  status.dataset.tone = tone;
  status.textContent = key ? t(key) : '';
  if (tone === 'error') status.scrollIntoView({block: 'nearest'});
}

function add(parent, tag, content, className) {
  const element = document.createElement(tag);
  if (content !== undefined) element.textContent = content;
  if (className) element.className = className;
  parent.append(element);
  return element;
}

function request(path, data, queue = current?.name) {
  const url = '/api/' + path + (queue ? '?queue=' + queue : '');
  if (preview) return preview.request(url, data);
  return desktopRequest(url, data, csrfToken);
}

async function run(work, pending = 'submitting') {
  if (busy) return;
  busy = true;
  const previousFocus = document.activeElement;
  const regions = document.querySelectorAll('.toolbar, .workspace-header, #connections, .workspace');
  for (const region of regions) region.inert = true;
  if (pending === 'generating') $('#generate').textContent = t(pending);
  notify(pending, 'pending');
  let focus;
  try {
    focus = await work();
  } catch (error) {
    const code = error.message === 'invalid_snapshot' ? 'invalid_import' : error.message;
    notify(Object.hasOwn(labels.en, code) ? code : 'error', 'error');
  } finally {
    busy = false;
    for (const region of regions) region.inert = false;
    if (pending === 'generating') $('#generate').textContent = t('generate');
    if (focus) focus.focus();
    else previousFocus?.focus({preventScroll: true});
  }
}

function createQueue(name) {
  return {name, drafts: new Map(), edits: new Map(), form: {}, blocked: new Set()};
}

function composerValues() {
  return Object.fromEntries(new FormData(composer));
}

function rememberComposer() {
  if (current) current.form = composerValues();
}

function hasEdits() {
  if (settingsDirty || (confirmation && $('#message-id').value)) return true;
  rememberComposer();
  for (const queue of queues.values()) {
    if (queue.edits.size || Object.values(queue.form).some(Boolean)) return true;
  }
  return false;
}

function loadQueue(name, discardSettings = false) {
  rememberComposer();
  run(async () => {
    const result = await request('drafts', undefined, name);
    csrfToken = result.token;
    canExit = result.can_exit;
    canSwitch = result.can_switch;
    if (!current && result.language) {
      language.value = chooseLanguage(result.language);
      translate();
    }
    const queue = queues.get(result.queue) || createQueue(result.queue);
    queue.drafts = new Map(result.drafts.map(draft => [draft.id, draft]));
    queue.blocked.clear();
    queues.set(queue.name, queue);
    if (current !== queue) {
      composer.reset();
      for (const [name, value] of Object.entries(queue.form)) fields.namedItem(name).value = value;
      $('#connections').open = false;
    }
    current = queue;
    if (current.name === 'work' && (!settingsDirty || discardSettings)) {
      setConnections(result.settings);
    }
    render();
    notify('');
  }, '');
}

function setConnections(value) {
  settings = value;
  connectionForm.reset();
  provider.value = value.provider;
  $('#model').value = value.model;
  $('#chat-id').value = value.chat_id;
  settingsDirty = false;
}

function showProvider() {
  const openai = provider.value === 'openai';
  $('#openai-fields').hidden = !openai;
  $('#key-fields').hidden = !openai && !settings?.has_openai_key && !$('#openai-key').value;
  $('#codex-fields').hidden = provider.value !== 'codex';
  $('#missing-codex').hidden = Boolean(settings?.codex_available);
  for (const {name, input, clear} of secretFields) {
    const stored = settings?.['has_' + name];
    input.placeholder = stored ? t('configured') : '';
    clear.parentElement.hidden = !stored;
    input.disabled = clear.checked;
  }
}

function openConnections(field) {
  $('#connections').open = true;
  field.focus();
}

function checkSaved() {
  if (!settingsDirty) return true;
  openConnections(connectionForm.querySelector('button[type="submit"]'));
  notify('applyFirst', 'error');
  return false;
}

function assistantReady() {
  if (current.name !== 'work') return false;
  if (settings.provider === 'openai') return settings.has_openai_key;
  return settings.provider === 'codex' && settings.codex_available;
}

function saveConnections(event) {
  event.preventDefault();
  if (current?.name !== 'work') return;
  const patch = {
    revision: settings.revision, provider: provider.value,
    chat_id: $('#chat-id').value.trim(),
  };
  if (provider.value === 'openai') patch.model = $('#model').value.trim();
  for (const {name, input, clear} of secretFields) {
    if (clear.checked) patch[name] = '';
    else if (input.value.trim()) patch[name] = input.value.trim();
  }
  run(async () => {
    const result = await request('settings', patch);
    setConnections(result.settings);
    render();
    notify('saved');
  });
}

function generate() {
  if (!assistantReady() || !checkSaved()) return;
  const notes = fields.notes;
  notes.setCustomValidity(notes.value.trim() ? '' : t('notes'));
  if (!notes.reportValidity()) {
    notes.setCustomValidity('');
    return;
  }
  if (fields.body.value && !window.confirm(t('replaceBody'))) return;
  run(async () => {
    const result = await request('generate', {
      body: notes.value, language: language.value, settings_revision: settings.revision,
    });
    if (typeof result.body !== 'string' || !result.body.trim()) throw new Error('generation_invalid');
    fields.body.value = result.body;
    current.generatedFrom = notes.value;
    notify('generated');
    return fields.body;
  }, 'generating');
}

function createDraft(event) {
  event.preventDefault();
  if (!current) return;
  const {title, source_url, body, notes} = composerValues();
  run(async () => {
    const {draft, duplicate} = await request('drafts', {title, source_url, body});
    current.drafts.delete(draft.id);
    current.drafts = new Map([[draft.id, draft], ...current.drafts]);
    renderDrafts();
    if (duplicate) {
      notify('duplicate');
      return;
    }
    composer.reset();
    // New notes may already belong to the next story.
    if (notes !== current.generatedFrom) fields.notes.value = notes;
    current.generatedFrom = undefined;
    notify('saved');
    return cardHeading(draft.id);
  });
}

async function readImportFile(file) {
  if (!file || !file.size || file.size > 1_000_000) throw new Error('invalid_import');
  try {
    return new TextDecoder('utf-8', {fatal: true}).decode(await file.arrayBuffer());
  } catch {
    throw new Error('invalid_import');
  }
}

function showImportResult() {
  if (!lastImport) {
    $('#import-result').textContent = '';
    return;
  }
  const {added, duplicates, skipped} = lastImport;
  $('#import-result').textContent = [
    t('importAdded') + ' ' + added,
    t('importDuplicates') + ' ' + duplicates,
    t('importSkipped') + ' ' + skipped,
  ].join(' · ');
}

function importFile(event) {
  event.preventDefault();
  if (current?.name !== 'work') return;
  run(async () => {
    lastImport = undefined;
    showImportResult();
    const text = await readImportFile($('#import-file').files[0]);
    lastImport = await request('import', {text});
    $('#import-form').reset();
    showImportResult();
    const result = await request('drafts');
    current.drafts = new Map(result.drafts.map(draft => [draft.id, draft]));
    current.blocked.clear();
    renderDrafts();
    notify('');
  });
}

function cardHeading(id) {
  return document.getElementById('draft-' + id);
}

function updateDraft(draft) {
  current.edits.delete(draft.id);
  current.drafts.set(draft.id, draft);
  renderDrafts();
  return cardHeading(draft.id);
}

function review(draft, action) {
  const body = current.edits.get(draft.id)?.body ?? draft.body;
  if (!body.trim()) return notify('invalid_draft', 'error');
  run(async () => {
    const payload = {revision: draft.revision, action, body};
    if (draft.sample) payload.sample_title = draft.title;
    const result = await request('drafts/' + draft.id + '/review', payload);
    notify(action === 'save' ? 'saved' : result.draft.status);
    return updateDraft(result.draft);
  });
}

function showConfirmation(draft, action) {
  if (busy || current.name !== 'work' || (action === 'send' && !checkSaved())) return;
  const resolving = action === 'resolve';
  const destination = resolving ? draft.destination : settings.chat_id;
  confirmation = {draft, action, destination, settingsRevision: settings.revision};
  $('#confirmation-title').textContent = t(resolving ? 'resolve' : 'preview');
  $('#confirmation-help').textContent = t(resolving ? 'resolveHelp' : 'sendHelp');
  $('#confirmation-destination').textContent = t('destination') + ' · ' + destination;
  $('#confirmation-text').textContent = draft.body;
  $('#message-id').value = '';
  $('#message-id').parentElement.hidden = !resolving;
  $('#message-id').required = resolving;
  $('#confirm').textContent = t(action);
  dialog.showModal();
}

function confirmDelivery(event) {
  event.preventDefault();
  if (!dialog.open || !confirmation || busy) return;
  const {action, destination, draft, settingsRevision} = confirmation;
  const payload = {confirmed: true, revision: draft.revision};
  if (action === 'send') {
    payload.chat_id = destination;
    payload.settings_revision = settingsRevision;
  } else {
    payload.message_id = $('#message-id').value;
  }
  dialog.close();
  run(async () => {
    let updated;
    try {
      const result = await request('drafts/' + draft.id + '/' + action, payload);
      updated = result.draft;
      if (!updated?.status) throw new Error();
    } catch (error) {
      if (action === 'send' && !Object.hasOwn(labels.en, error.message)) {
        current.blocked.add(draft.id);
        renderDrafts();
        throw new Error('deliveryUnknown');
      }
      throw error;
    }
    notify(updated.status, updated.status === 'sent' ? 'success' : 'error');
    return updateDraft(updated);
  }, action === 'send' ? 'sending' : 'submitting');
}

function button(parent, action, click, primary = false) {
  const element = add(parent, 'button', t(action), primary ? 'primary' : 'secondary');
  element.dataset.action = action;
  element.onclick = click;
  return element;
}

function showConflict(card, edit, latest) {
  if (latest) add(card, 'pre', latest.body, 'message-body');
  add(card, 'p', t('conflict'), 'hint');
  const label = add(card, 'label');
  add(label, 'span', t('localText'));
  const text = add(label, 'textarea');
  text.rows = 4;
  text.value = edit.body;
  text.readOnly = true;
  button(card, 'discardEdits', () => {
    if (!window.confirm(t('discard'))) return;
    current.edits.delete(edit.draft.id);
    renderDrafts();
    (cardHeading(edit.draft.id) || $('#refresh')).focus();
  });
}

function editDraft(card, draft, edit) {
  const label = add(card, 'label');
  add(label, 'span', t('body'));
  const text = add(label, 'textarea');
  text.rows = 4;
  text.dir = 'auto';
  text.value = edit?.body ?? draft.body;
  const actions = add(card, 'div', undefined, 'actions');
  button(actions, 'approve', () => review(draft, 'approve'), true);
  const save = button(actions, 'save', () => review(draft, 'save'));
  save.disabled = !edit;
  if (draft.status === 'draft') button(actions, 'return', () => review(draft, 'return'));
  text.oninput = () => {
    save.disabled = text.value === draft.body;
    if (save.disabled) current.edits.delete(draft.id);
    else current.edits.set(draft.id, {draft, body: text.value});
  };
}

function deliveryActions(card, draft) {
  add(card, 'pre', draft.body, 'message-body');
  if (draft.destination) {
    add(card, 'p', t('destination') + ' · ' + draft.destination, 'receipt');
  }
  if (draft.message_id) add(card, 'p', t('messageId') + ' · ' + draft.message_id, 'receipt');
  if (current.blocked.has(draft.id)) {
    add(card, 'p', t('deliveryUnknown'), 'hint');
    return;
  }
  const unresolved = ['sending', 'uncertain'].includes(draft.status);
  if (unresolved) add(card, 'p', t('resolveHelp'), 'hint');
  if (draft.status === 'rejected') add(card, 'p', t('rejectedHelp'), 'hint');
  if (draft.status === 'sent') return;

  const actions = add(card, 'div', undefined, 'actions');
  if (current.name === 'work') {
    if (draft.status === 'approved') {
      if (settings?.chat_id && settings.has_telegram_token) {
        button(actions, 'preview', () => showConfirmation(draft, 'send'), true);
      } else {
        const input = settings?.has_telegram_token ? $('#chat-id') : $('#telegram-token');
        button(actions, 'setupTelegram', () => openConnections(input));
      }
    }
    if (unresolved) button(actions, 'resolve', () => showConfirmation(draft, 'resolve'));
  }
  if (['approved', 'rejected'].includes(draft.status)) {
    button(actions, 'return', () => review(draft, 'return'));
  }
}

function displayDraft(draft, edit) {
  if (current.name !== 'demo' || !draft.sample) return draft;
  if (edit?.draft.revision === draft.revision) return edit.draft;
  return {...draft, title: t(draft.sample + 'Title'), body: t(draft.sample + 'Body')};
}

function renderDrafts() {
  const fragment = document.createDocumentFragment();
  const ids = new Set([...current.drafts.keys(), ...current.edits.keys()]);
  if (!ids.size) add(fragment, 'p', t('empty'), 'empty');
  for (const id of ids) {
    const edit = current.edits.get(id);
    const latest = current.drafts.get(id);
    const draft = latest ? displayDraft(latest, edit) : edit.draft;
    const card = add(fragment, 'article', undefined, 'draft-card');
    card.dataset.status = draft.status;
    card.dataset.id = id;
    const heading = add(card, 'h3', draft.title);
    heading.id = 'draft-' + id;
    heading.tabIndex = -1;
    card.setAttribute('aria-labelledby', heading.id);
    add(card, 'p', latest ? t(latest.status) : t('not_found'), 'state');
    if (draft.source_url) {
      const source = add(card, 'p', t('source') + ' · ', 'source');
      if (/^https?:\/\//i.test(draft.source_url)) {
        const link = add(source, 'a', draft.source_url);
        link.href = draft.source_url;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
      } else {
        add(source, 'span', draft.source_url);
      }
    }
    if (edit && (!latest || latest.revision !== edit.draft.revision)) showConflict(card, edit, latest);
    else if (['draft', 'returned'].includes(draft.status)) editDraft(card, draft, edit);
    else deliveryActions(card, draft);
  }
  draftList.replaceChildren(fragment);
}

function render() {
  const work = current?.name === 'work';
  $('.workspace').hidden = !current;
  $('.workspace-header').hidden = !current || Boolean(preview);
  $('#connections').hidden = !work;
  $('#import').hidden = !work;
  showImportResult();
  $('#exit').hidden = !current || !canExit;
  $('#refresh').hidden = Boolean(preview);
  $('.queue-switch').hidden = !canSwitch;
  if (!current) return;
  for (const button of document.querySelectorAll('[data-queue]')) {
    button.setAttribute('aria-pressed', String(button.dataset.queue === current.name));
  }
  $('#intro').textContent = t(work ? 'workHelp' : 'demoHelp');
  $('#setup-assistant').hidden = !work || assistantReady();
  $('#assistant').hidden = !assistantReady();
  showProvider();
  renderDrafts();
}

function quit() {
  if (!canExit || !window.confirm(t('confirmExit'))) return;
  run(async () => {
    await request('exit', {});
    composer.reset();
    connectionForm.reset();
    $('#import-form').reset();
    lastImport = undefined;
    draftList.replaceChildren();
    queues.clear();
    settingsDirty = false;
    current = settings = undefined;
    render();
    notify('exited');
  });
}

language.onchange = () => {
  try {
    if (!preview) localStorage.setItem(languageKey, language.value);
  } catch {
    // The URL still retains the choice for a reload.
  }
  const url = new URL(location.href);
  url.searchParams.set('lang', language.value);
  history.replaceState(null, '', url);
  translate();
  if (!preview && current) {
    run(async () => {
      await request('language', {language: language.value});
    }, '');
  }
};
for (const button of document.querySelectorAll('[data-queue]')) {
  button.onclick = () => {
    if (canSwitch && button.dataset.queue !== current?.name) loadQueue(button.dataset.queue);
  };
}
$('#refresh').onclick = () => {
  if (settingsDirty && current.name === 'work' && !window.confirm(t('discard'))) return;
  loadQueue(current.name, true);
};
connectionForm.oninput = () => {
  settingsDirty = true;
  showProvider();
};
provider.onchange = connectionForm.oninput;
connectionForm.onsubmit = saveConnections;
$('#setup-assistant').onclick = () => openConnections(provider);
$('#generate').onclick = generate;
composer.onsubmit = createDraft;
$('#import-form').onsubmit = importFile;
$('#cancel').onclick = () => dialog.close();
dialog.onclose = () => { if (!dialog.open) confirmation = undefined; };
$('#confirm-form').onsubmit = confirmDelivery;
$('#exit').onclick = quit;
window.addEventListener('beforeunload', event => {
  if (!hasEdits()) return;
  event.preventDefault();
  event.returnValue = true;
});

if (preview) {
  $('#preview-notice').hidden = false;
  $('#preview-download').href = preview.downloadUrl;
}
language.value = chooseLanguage();
translate();
loadQueue();
