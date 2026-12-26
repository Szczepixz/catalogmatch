// Offline M2.1D browser worker. Each input line requests one real form download.
const assert = require('node:assert/strict');
const {createInterface} = require('node:readline');
const {pathToFileURL} = require('node:url');
const {join} = require('node:path');
const {chromium} = require('playwright');

const [, , html, directory] = process.argv;
const send = result => console.log(JSON.stringify(result));
const missing = 'Brak informacji';

async function review(page, job) {
  const query = page.locator('#query');
  const ref = page.locator('#ref');
  await query.selectOption(job.id);
  assert.equal(await page.locator('#status').textContent(), '');
  const options = await ref.locator('option').evaluateAll(nodes =>
    nodes.map(o => [o.value, o.textContent]));
  assert.deepEqual(options, job.options);
  await ref.selectOption(job.alias);

  for (const side of ['left', 'right']) {
    const labels = page.locator('#' + side + ' label');
    const values = await labels.evaluateAll(nodes => nodes.map(label => {
      const box = label.querySelector('input');
      return [box.value, label.querySelector('strong').textContent,
              label.lastChild.textContent, box.disabled, box.checked];
    }));
    assert.equal(values.length, Object.keys(job[side]).length);
    for (const [field, raw] of Object.entries(job[side])) {
      const index = values.findIndex(row => row[0] === field);
      assert.deepEqual(values[index], [field, field, '\n' + (raw || missing), !raw, false]);
      if (raw) await labels.nth(index).locator('input').check();
    }
  }
  const cells = await page.locator('#comparison tr').evaluateAll(rows =>
    rows.map(row => Array.from(row.cells, cell => [
      cell.firstChild.textContent, cell.querySelector('small')?.textContent ?? null
    ])));
  const expected = Object.entries(job.comparison).map(([field, entries]) => [
    [field === 'condition' ? 'Stan produktu' : 'Czas reakcji', null],
    ...[entries.offer, entries.reference].map(entry => [entry.value ?? missing, entry.field])
  ]);
  assert.deepEqual(cells, expected);

  const action = page.locator(job.match ? '#pairMatch' : '#unresolved');
  await action.check();
  await page.locator('#reason').fill(job.reason);
  await page.locator('form button').click();
  assert.equal(await page.locator('#status').textContent(), 'Zapisano decyzję w tej przeglądarce.');
  // Reopen the case to exercise restoration before downloading the stored draft.
  await query.selectOption({index: job.position === 1 ? 1 : 0});
  await query.selectOption(job.id);
  assert.equal(await page.locator('#status').textContent(), 'Odczytano zapisaną decyzję.');
  assert.equal(await ref.inputValue(), job.alias);
  assert.equal(await action.isChecked(), true);
  assert.equal(await page.locator('#reason').inputValue(), job.reason);
  for (const side of ['left', 'right']) {
    const selected = await page.locator('#' + side + ' input:checked').evaluateAll(
      nodes => nodes.map(node => node.value));
    assert.deepEqual(selected.sort(), Object.keys(job[side]).filter(k => job[side][k]).sort());
  }
  const [download] = await Promise.all([
    page.waitForEvent('download'), page.locator('#download').click()
  ]);
  const filename = 'catalogmatch-offer-' + job.position + '-decision.json';
  assert.equal(download.suggestedFilename(), filename);
  await download.saveAs(join(directory, filename));
}

async function main() {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_EXECUTABLE});
  try {
    const context = await browser.newContext({acceptDownloads: true, offline: true});
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', err => errors.push(err.message));
    const start = performance.now();
    await page.goto(pathToFileURL(html).href);
    await page.locator('#left input').first().waitFor();
    const load = performance.now() - start;
    assert.deepEqual(errors, []);
    assert.equal(await page.evaluate(() => localStorage.length), 0);
    const offers = await page.locator('#query option').evaluateAll(rows => rows.map(o => o.value));
    const lines = createInterface({input: process.stdin, crlfDelay: Infinity});
    send({offers, load_ms: load, browser: browser.version(), node: process.version,
          playwright: require('playwright/package.json').version});
    for await (const line of lines) {
      const job = JSON.parse(line);
      const begin = performance.now();
      await review(page, job);
      assert.deepEqual(errors, []);
      send({id: job.id, browser_ms: performance.now() - begin});
    }
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exit(1); });
