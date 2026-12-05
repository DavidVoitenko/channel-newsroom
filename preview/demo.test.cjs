const assert = require('node:assert/strict');
const {readdirSync, readFileSync} = require('node:fs');
const {join} = require('node:path');
const {test} = require('node:test');
const vm = require('node:vm');

const site = join(__dirname, '..', 'dist', 'preview');

function demo() {
  const window = {};
  vm.runInNewContext(readFileSync(join(site, 'demo.js'), 'utf8'), {
    window, URL, location: {origin: 'https://example.test'},
  });
  return window.channelNewsroomPreview;
}

async function review(demo, draft, action, body = draft.body) {
  const result = await demo.request(`/api/drafts/${draft.id}/review?queue=demo`, {
    body, action, revision: draft.revision,
  });
  return result.draft;
}

test('build uses only relative panel assets and has an isolated demo transport', () => {
  const html = readFileSync(join(site, 'index.html'), 'utf8');
  assert.deepEqual(readdirSync(site).sort(), ['demo.js', 'index.html', 'labels.js', 'panel.css', 'panel.js']);
  const assets = [...html.matchAll(/(?:src|href)="\.\/([^"/]+)"/g)].map(match => match[1]);
  for (const asset of ['demo.js', 'labels.js', 'panel.js', 'panel.css']) {
    assert.ok(assets.includes(asset));
  }
  assert.ok(html.indexOf('demo.js') < html.indexOf('panel.js'));
  assert.doesNotMatch(html, /panel-transport\.js/);
  assert.match(html, /connect-src 'none'/);
  assert.match(html, /form-action 'none'/);
});

test('all 15 panel dictionaries contain every English key and every template label', () => {
  const html = readFileSync(join(site, 'index.html'), 'utf8');
  const available = [...html.matchAll(/<option value="([a-z]+)" lang=/g)].map(match => match[1]);
  const translations = vm.runInNewContext(readFileSync(join(site, 'labels.js'), 'utf8') + '\nlabels;');
  assert.equal(available.length, 15);
  assert.deepEqual(available.sort(), Object.keys(translations).sort());

  const englishKeys = Object.keys(translations.en).sort();
  const requiredKeys = new Set([
    ...Array.from(html.matchAll(/data-label="([^"\s]+)"/g), match => match[1]),
    'previewLibraryTitle', 'previewLibraryBody', 'previewBusTitle', 'previewBusBody',
  ]);
  for (const key of requiredKeys) {
    assert.ok(Object.hasOwn(translations.en, key), `English is missing ${key}`);
  }
  for (const language of available) {
    const dictionary = translations[language];
    assert.deepEqual(Object.keys(dictionary).sort(), englishKeys, `${language} keys differ from English`);
    for (const [key, value] of Object.entries(dictionary)) {
      assert.ok(typeof value === 'string' && value.trim(), `${language} has empty or invalid ${key}`);
    }
  }
});

test('adding, saving, approving and returning works in one tab only', async () => {
  const tab = demo();
  const initial = await tab.request('/api/drafts');
  assert.equal(initial.queue, 'demo');
  assert.equal(initial.can_switch, false);
  assert.equal(initial.can_exit, false);
  assert.equal(initial.drafts.length, 2);

  const fields = {title: 'Preview check', source_url: '', body: 'Original draft'};
  const {draft, duplicate} = await tab.request('/api/drafts?queue=demo', fields);
  assert.equal(duplicate, false);
  const edited = await review(tab, draft, 'save', 'Changed draft');
  assert.equal(edited.body, 'Changed draft');
  assert.equal(edited.status, 'draft');
  await assert.rejects(review(tab, draft, 'approve'), /invalid_draft/);
  const approved = await review(tab, edited, 'approve');
  assert.equal(approved.status, 'approved');
  const returned = await review(tab, approved, 'return');
  assert.equal(returned.status, 'returned');
  const repeat = await tab.request('/api/drafts', fields);
  assert.equal(repeat.duplicate, true);
  assert.equal(repeat.draft.body, 'Changed draft');

  await assert.rejects(tab.request('/api/settings', {}), /not_found/);
  await assert.rejects(tab.request('/api/drafts?queue=work'), /not_found/);
  await assert.rejects(tab.request(`/api/drafts/${draft.id}/send`, {}), /not_found/);
  const newTab = await demo().request('/api/drafts');
  assert.equal(newTab.drafts.length, 2);
});

test('example translations preserve saved edits and user drafts', async () => {
  const tab = demo();
  const translations = {
    previewLibraryTitle: 'Localized library', previewLibraryBody: 'Localized body',
  };
  const sample = tab.setLanguage(translations).find(draft => draft.title === 'Localized library');
  assert.equal(sample.body, 'Localized body');

  const approved = await review(tab, sample, 'approve');
  assert.equal(approved.body, 'Localized body');
  const english = tab.setLanguage({}).find(draft => draft.id === sample.id);
  assert.equal(english.title, 'Localized library');
  assert.equal(english.body, 'Localized body');
  assert.equal(english.status, 'approved');
  assert.equal(english.revision, approved.revision);
  const returned = await review(tab, english, 'return', 'My edit');
  assert.equal(returned.body, 'My edit');

  const {draft: userDraft} = await tab.request('/api/drafts', {
    title: 'User draft', source_url: '', body: 'User content',
  });
  const localized = tab.setLanguage(translations);
  assert.equal(localized.find(draft => draft.id === sample.id).body, 'My edit');
  assert.equal(localized.find(draft => draft.id === userDraft.id).body, 'User content');
});
