// Focused offline UI regression, independent of the frozen pilot and its answer key.
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {mkdtempDisposableSync, readFileSync, writeFileSync} = require('node:fs');
const {tmpdir} = require('node:os');
const {join} = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');

function cli(module, ...args) {
  const configured = process.env.CATALOGMATCH_PYTHON;
  const fallback = process.platform === 'win32' ? ['py', '-3.12'] : ['python3.12'];
  const [python, ...flags] = configured ? [configured] : fallback;
  return execFileSync(python, [...flags, '-m', module, ...args], {encoding: 'utf8'}).trim();
}

const hostile = '</script><img src=x onerror=alert(1)>';
const longId = hostile + 'x'.repeat(500);
const fields = ',title,manufacturer,model,part_number,condition,response_time,description\n';
const catalog = 'catalog_id' + fields + `other,LX24-EU,Other,LX24-EU,P1,New,1 ms,Monitor
003,LX24-EU,Luma,LX24-EU,P1,New,5 ms,Monitor
002,LX24-EU,Luma,LX24-EU,P1,New,5 ms,"Monitor
+ dock"
open,LX24-EU,Luma,LX24-EU,P1,Open box,5 ms,Monitor
pair,LX24-EU,Luma,LX24-EU,P1,New,5 ms,Two monitors
veto,LX24-EU,Luma,LX24-EU,P2,New,5 ms,Monitor
01,LX27-UK,Luma,LX27-UK,P3,New,1 ms,Monitor
1,LX27-UK,Luma,LX27-UK,P3,New,1 ms,Monitor
uk,LX27-UK,Luma,LX27-UK,P4,New,5 ms,IPS 75 Hz
${longId},LX32,Luma,LX32,,,,"${hostile}
${'z'.repeat(600)}"
`;
const offers = 'offer_id' + fields + `blank,,Luma,LX24-EU,P1,New,,Monitor
region,LX24-UK,Luma,LX24-UK,P1,New,,Monitor
veto,LX24-EU,Luma,LX24-EU,P9,New,,Monitor
four,LX24-EU,Luma,LX24-EU,P1,New,5 ms,"Monitor
+ dock"
five,LX24-EU,Luma,LX24-EU,,Open box,5 ms,Monitor
one,LX27-UK 120 Hz,Luma,LX27-UK,P4,New,5 ms,Monitor
two,LX27-UK,Luma,LX27-UK,P3,New,1 ms,Monitor
three,LX27-UK,Luma,LX27-UK,,New,1 ms,Monitor
unsafe,LX32,Luma,LX32,,  ,,"${hostile}"
`;

async function checkForm(page, dir) {
  const file = name => join(dir, name);
  const html = file('review.html');
  writeFileSync(file('offers.csv'), offers);
  writeFileSync(file('catalog.csv'), catalog);
  cli('monitor_batch', 'prepare', file('offers.csv'), file('catalog.csv'), html);
  await page.goto(pathToFileURL(html).href);
  assert.equal(await page.locator('html').getAttribute('lang'), 'en');
  assert.equal(await page.title(), 'CatalogMatch · Product Matching Review');
  const query = page.getByRole('combobox', {name: 'Supplier Offer'});
  const ref = page.getByRole('combobox', {name: 'Catalog Reference'});
  const toggle = page.locator('#variants summary');
  assert.match(await toggle.textContent(), /^Compare Variants/);
  const table = page.locator('#variantTable');
  const current = table.locator('[aria-current]');
  const labels = () => table.locator('thead bdi').allTextContents();
  const cells = field => table.getByRole('row').filter({has: page.getByText(field, {exact: true})})
    .locator('td').allTextContents();
  const inspect = alias => table.getByRole('button', {name: 'Inspect ' + alias + ' ·'}).click();
  const reason = page.getByRole('textbox', {name: 'Decision Rationale'});
  const match = page.getByRole('checkbox', {name: 'Mark as a Match'});
  const unresolved = page.getByRole('checkbox', {name: 'Leave Unresolved'});
  const save = page.getByRole('button', {name: 'Save Decision'});
  const downloadButton = page.getByRole('button', {name: 'Download Decision (JSON)'});
  const status = page.locator('#status');
  const selected = () => page.locator('input:checked').evaluateAll(nodes => nodes.map(n => n.id || n.value));
  async function open(id, key = 'Enter') {
    await query.selectOption(id);
    assert.equal(await table.locator('td').count(), 0);
    await toggle.press(key);
    await table.locator('td').first().waitFor();
  }
  async function saveAndImport(id) {
    await save.click();
    assert.equal(await status.textContent(), 'Decision saved in this browser.');
    const [download] = await Promise.all([page.waitForEvent('download'), downloadButton.click()]);
    const path = file(id + '.json');
    await download.saveAs(path);
    const decision = JSON.parse(readFileSync(path, 'utf8'));
    assert.deepEqual(Object.keys(decision).sort(), ['action', 'catalog_ids', 'comparisons', 'evidence',
      'format', 'inspected', 'packet', 'query', 'reason', 'references']);
    assert.equal(decision.query, id);
    assert.equal(cli('operator_decision_import', path, html, file('decisions.sqlite')), 'Imported');
    return decision;
  }

  for (const [id, message] of [
    ['blank', /No model code was detected/],
    ['region', /No catalog title has the same set of model codes/],
    ['veto', /Identifier differences \(manufacturer, part number\) excluded 6 references/],
  ]) {
    await open(id);
    assert.match(await page.locator('#suggestions').textContent(), message);
    await ref.selectOption('R3');
    assert.deepEqual(await labels(), [id, 'R3 · 002']);
    if (id === 'blank') assert.equal((await cells('<page title>'))[0], 'Not Provided');
    assert.equal(await table.locator('.outside').count(), 0);
  }
  await open('one');
  assert.equal(await page.locator('#suggestions strong').textContent(), '1 suggestion to review.');
  assert.deepEqual(await labels(), ['one', 'R9 · uk']);
  assert.deepEqual(await cells('<page title>'), ['LX27-UK 120 Hz', 'LX27-UK']);
  assert.deepEqual(await cells('description'), ['Monitor', 'IPS 75 Hz']);
  assert.deepEqual(await cells('response time'), ['5 ms', '5 ms']);
  await open('two');
  assert.deepEqual(await labels(), ['two', 'R7 · 01', 'R8 · 1']);
  await open('three');
  assert.deepEqual(await labels(), ['three', 'R7 · 01', 'R8 · 1', 'R9 · uk']);
  assert.equal(await page.locator('#suggestions strong').textContent(), '3 suggestions to review.');
  assert.deepEqual(await ref.locator('option', {hasText: 'Suggestion'}).allTextContents(),
    ['R7 · 01 · Suggestion', 'R8 · 1 · Suggestion', 'R9 · uk · Suggestion']);

  const group = ['R2 · 003', 'R3 · 002', 'R4 · open', 'R5 · pair'];
  await open('five');
  assert.deepEqual(await labels(), ['five', ...group, 'R6 · veto', 'R1 · other']);
  await open('four', 'Space');
  assert.match(await page.locator('#suggestions').textContent(), /4 references qualify.*limit is 3/);
  assert.deepEqual(await labels(), ['four', ...group, 'R1 · other']);
  assert.equal(await ref.locator('option').count(), 10);
  assert.equal(await ref.locator('option', {hasText: 'Suggestion'}).count(), 0);
  await ref.selectOption('R6');
  assert.deepEqual(await labels(), ['four', ...group, 'R6 · veto']);
  assert.match(await table.locator('th.outside').textContent(), /Outside the Group/);
  assert.deepEqual(await selected(), []);
  await reason.fill('Two inspected records');
  for (const [alias, field] of [['R3', 'description'], ['R2', 'model name']]) {
    await inspect(alias);
    assert.deepEqual(await labels(), ['four', ...group]);
    assert.equal(await ref.inputValue(), alias);
    assert.deepEqual(await selected(), []);
    for (const side of ['left', 'right']) await page.locator(`#${side} input[value="${field}"]`).check();
    await match.check();
    await toggle.press('Enter');
    await toggle.press('Space');
    assert.deepEqual(await selected(), [field, field, 'pairMatch']);
  }
  await inspect('R3');
  assert.deepEqual(await cells('condition'), ['New', 'New', 'New', 'Open box', 'New']);
  assert.deepEqual(await cells('description'),
    ['Monitor\n+ dock', 'Monitor', 'Monitor\n+ dock', 'Monitor', 'Two monitors']);
  assert.deepEqual(await selected(), ['description', 'description', 'pairMatch']);
  const multi = await saveAndImport('four');
  assert.deepEqual(multi.references, ['R2', 'R3']);
  assert.equal(multi.inspected, 'R3');
  assert.deepEqual(multi.evidence.R6, {left: [], right: [], match: false});
  assert.deepEqual(multi.evidence.R2, {left: ['model name'], right: ['model name'], match: true});
  assert.deepEqual(Object.keys(multi.comparisons), ['R2', 'R3']);
  assert.equal(multi.reason, 'Two inspected records');

  await open('one');
  await unresolved.check();
  await ref.selectOption('R2');
  assert.deepEqual(await labels(), ['one', 'R9 · uk', 'R2 · 003']);
  await page.locator('#left input[value="model name"]').check();
  await page.locator('#right input[value="model name"]').check();
  await reason.fill('Check the suffix');
  await toggle.press('Enter');
  assert.deepEqual(await selected(), ['model name', 'model name', 'unresolved']);
  const decision = await saveAndImport('one');
  assert.equal(decision.action, 'unresolved');
  assert.deepEqual(decision.references, []);
  assert.equal(decision.inspected, 'R2');
  assert.deepEqual(Object.keys(decision.comparisons), ['R2']);
  await page.reload();
  await open('four');
  assert.equal(await status.textContent(), 'Saved decision restored.');
  assert.equal(await ref.inputValue(), 'R3');
  assert.equal(await reason.inputValue(), multi.reason);
  assert.deepEqual(await selected(), ['description', 'description', 'pairMatch']);

  // Just above the mobile breakpoint a partly visible button can receive focus.
  await page.setViewportSize({width: 681, height: 800});
  await open('five');
  await page.keyboard.press('Tab');
  for (const alias of ['R2', 'R3', 'R4', 'R5', 'R6']) {
    await page.keyboard.press('Tab');
    const focused = table.locator('button:focus-visible');
    assert.ok((await focused.getAttribute('aria-label')).includes(alias + ' ·'));
    assert.ok(await focused.evaluate(button => {
      const bounds = document.getElementById('variantScroll').getBoundingClientRect();
      const column = button.parentElement.getBoundingClientRect();
      return column.right <= bounds.right + 1 && column.left >= bounds.left;
    }));
  }
  await page.setViewportSize({width: 390, height: 844});
  await open('five');
  for (let i = 0; i < 4; i++) await page.keyboard.press('Tab');
  await page.keyboard.press('Enter');
  assert.equal(await ref.inputValue(), 'R4');
  assert.equal(await current.evaluate(el => el.matches(':focus-visible')), true);
  assert.deepEqual(await selected(), []);
  await open('unsafe');
  assert.deepEqual(await labels(), ['unsafe', 'R10 · ' + longId]);
  assert.deepEqual(await cells('description'), [hostile, hostile + '\n' + 'z'.repeat(600)]);
  assert.deepEqual(await cells('condition'), ['Not Provided', 'Not Provided']);
  assert.equal(await table.locator('img,script,input').count(), 0);
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390);
  const scroll = page.locator('#variantScroll');
  await scroll.evaluate(el => { el.scrollTop = el.scrollHeight; });
  assert.equal(await table.locator('thead').evaluate(el => el.getBoundingClientRect().bottom
    <= document.getElementById('variantScroll').getBoundingClientRect().top + 1), true);

  cli('operator_demo', file('demo.html'));
  await page.goto(pathToFileURL(file('demo.html')).href);
  assert.equal(await page.locator('html').getAttribute('lang'), 'en');
  await query.selectOption('open-box');
  assert.equal(await toggle.isVisible(), false);
  assert.equal(await ref.inputValue(), 'A');
  assert.deepEqual(await page.locator('#comparison tr td:first-child').allTextContents(),
    ['Response Time', 'Product Condition']);
  await downloadButton.click();
  assert.equal(await status.textContent(), 'Save a decision before downloading it.');
  await save.click();
  assert.equal(await status.textContent(), 'Enter a decision rationale.');
  await reason.fill('The conditions differ.');
  await save.click();
  assert.equal(await status.textContent(), 'Mark a reference as a match or choose Leave Unresolved.');
  await unresolved.check();
  await save.click();
  assert.equal(await status.textContent(), 'Select evidence on both sides for A and enter a decision rationale.');
}

async function main() {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_EXECUTABLE});
  const dir = mkdtempDisposableSync(join(tmpdir(), 'catalogmatch-variants-'));
  try {
    const page = await browser.newPage({offline: true, locale: 'pl-PL'});
    page.setDefaultTimeout(5000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('dialog', dialog => { errors.push(dialog.message()); return dialog.dismiss(); });
    await checkForm(page, dir.path);
    assert.deepEqual(errors, []);
    console.log('Variant comparison passed in Chromium', browser.version());
  } finally {
    await browser.close();
    dir.remove();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
