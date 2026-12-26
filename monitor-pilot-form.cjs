// Read-only M2.2C capture. Only the form enters this process. No audit or decision jobs.
const {appendFileSync, writeFileSync} = require('node:fs');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');

// Read rendered text in the page, including scrollable columns. A hidden element's
// innerText alone can fall back to textContent. https://developer.mozilla.org/en-US/docs/Web/API/HTMLElement/innerText
function observe(stage) {
  const get = selector => document.querySelector(selector);
  const visible = el => el.checkVisibility({opacityProperty: true, visibilityProperty: true});
  const text = el => visible(el) ? el.innerText : null;
  const ref = get('#ref');
  const table = get('#variantTable');
  const state = {
    inspected: ref.value, open: get('#variants').open, rows: table.rows.length,
    checked: Array.from(document.querySelectorAll('input:checked'), el => el.id || el.value),
    summary: text(get('#summary')), reason: get('#reason').value,
    status: get('#status').textContent, stored: localStorage.length,
  };
  if (stage === 'closed') return state;
  if (stage === 'initial') {
    const offer = get('#query');
    return {
      id: offer.value, label: offer.selectedOptions[0].label, state,
      explanation: text(get('#suggestions')), toggle: text(get('#variants summary')),
      options: Array.from(ref.options, o => [o.value, o.label]),
      available: visible(ref) && !ref.disabled &&
        Array.from(ref.options).every(o => !o.matches(':disabled') && !o.hidden),
    };
  }
  return {
    state, scope: text(get('#variantScope')), guidance: text(get('#variants p')),
    headers: Array.from(table.tHead.rows[0].cells, text),
    fields: Array.from(table.tBodies[0].rows, row => Array.from(row.cells, text)),
  };
}

async function main(html) {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_EXECUTABLE});
  try {
    const page = await browser.newPage({offline: true, locale: 'pl-PL'});
    page.setDefaultTimeout(5000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('dialog', dialog => { errors.push(dialog.message()); return dialog.dismiss(); });
    await page.goto(pathToFileURL(html).href);
    const offers = page.getByRole('combobox', {name: 'Supplier Offer'});
    const refs = page.getByRole('combobox', {name: 'Catalog Reference'});
    const toggle = page.locator('#variants summary');
    const cell = page.locator('#variantTable td').first();
    const count = await offers.locator('option').count();
    const timings = [];
    writeFileSync('observations.jsonl', '', {flag: 'wx'});
    for (let index = 0; index < count; index++) {
      await offers.selectOption({index});
      const observed = await page.evaluate(observe, 'initial');
      const start = performance.now();
      await toggle.press('Enter');
      await cell.waitFor({state: 'visible'});
      timings.push({id: observed.id, expand_ms: performance.now() - start});
      observed.expanded = await page.evaluate(observe, 'table');
      // Exercise manual inspection without knowing membership or the target.
      await refs.selectOption({index: observed.options.length - 1});
      observed.manual = await page.evaluate(observe, 'table');
      await toggle.press('Space');
      await cell.waitFor({state: 'detached'});
      observed.closed = await page.evaluate(observe, 'closed');
      appendFileSync('observations.jsonl', JSON.stringify(observed) + '\n');
      if (errors.length) throw new Error(observed.id + ': ' + errors.join(', '));
    }
    writeFileSync('browser.json', JSON.stringify({
      browser: browser.version(), playwright: require('playwright/package.json').version,
      node: process.version, lang: await page.locator('html').getAttribute('lang'), timings,
    }, null, 2), {flag: 'wx'});
  } finally {
    await browser.close();
  }
}

main(process.argv[2]).catch(error => { console.error(error); process.exitCode = 1; });
