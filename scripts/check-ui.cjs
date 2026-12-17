const { chromium } = require('/home/hatch/workspace/wagmi-fork/node_modules/playwright');

const target = process.argv[2] || 'file:///home/hatch/workspace/ajo-lock/web/index.html';
const label = process.argv[3] || 'local';

async function runViewport(browser, name, viewport, screenshot) {
  const context = await browser.newContext({ viewport, permissions: ['clipboard-read', 'clipboard-write'] });
  const page = await context.newPage();
  const errors = [];
  const failed = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
  page.on('requestfailed', req => failed.push(req.url() + ' ' + (req.failure() || {}).errorText));
  await page.goto(target, { waitUntil: 'domcontentloaded', timeout: 45000 });
  await page.waitForTimeout(1800);

  const initial = await page.evaluate(() => ({
    title: document.title,
    heading: document.querySelector('h1')?.textContent.trim(),
    overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    bodyOverflow: document.body.scrollWidth - document.documentElement.clientWidth,
    liveStatus: document.querySelector('#liveStatus')?.textContent,
    readState: document.querySelector('#readState')?.textContent,
    proofRows: document.querySelectorAll('.proof-row').length,
    buttons: [...document.querySelectorAll('button')].map(b => b.id || b.dataset.cheat || b.textContent.trim()),
    realmPath: document.querySelector('#realmPath')?.textContent.trim(),
    metric: document.querySelector('.metric strong')?.textContent,
    txMetric: document.querySelectorAll('.metric strong')[1]?.textContent,
  }));

  const clicks = [];
  async function click(selector, note) {
    await page.locator(selector).scrollIntoViewIfNeeded();
    await page.click(selector);
    await page.waitForTimeout(180);
    const state = await page.evaluate(() => ({
      pot: document.querySelector('#potValue')?.textContent,
      turn: document.querySelector('#turnLine')?.textContent.trim(),
      log: document.querySelector('#demoLog')?.textContent.trim().slice(0, 240),
      copy: document.querySelector('#copyStatus')?.textContent,
      readState: document.querySelector('#readState')?.textContent,
    }));
    clicks.push({ selector, note, ...state });
  }

  await click('[data-cheat="early"]', 'early refusal');
  await click('[data-cheat="early"]', 'early second tap');
  await click('[data-cheat="reorder"]', 'reorder refusal');
  await click('[data-cheat="redirect"]', 'redirect refusal');
  await click('#payNext', 'pay Ada');
  await click('#payNext', 'pay Bola');
  await click('#releasePot', 'release before full');
  await click('#payNext', 'pay Chidi');
  await click('#payNext', 'pay when full');
  await click('[data-cheat="double"]', 'release then second refused');
  await click('#releasePot', 'release after payout');
  await click('#payNext', 'round 2 pay');
  await click('#resetDemo', 'reset');
  await click('#resetDemo', 'reset second tap');
  await click('#copyPath', 'copy realm path');
  await click('#copyPath', 'copy second tap');
  await click('#loadLive', 'refresh live');
  await page.waitForTimeout(2500);
  await click('#loadLive', 'refresh live second tap');
  await page.waitForTimeout(2500);

  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(350);
  await page.screenshot({ path: screenshot, fullPage: false });

  await page.reload({ waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(1200);
  const afterRefresh = await page.evaluate(() => ({
    heading: document.querySelector('h1')?.textContent.trim(),
    pot: document.querySelector('#potValue')?.textContent,
    overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    log: document.querySelector('#demoLog')?.textContent.trim().slice(0, 160),
  }));

  await context.close();
  return { name, viewport, screenshot, initial, clicks, afterRefresh, errors, failed };
}

(async () => {
  const browser = await chromium.launch({
    executablePath: '/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome',
    args: ['--no-sandbox'],
  });
  const results = [];
  results.push(await runViewport(browser, 'desktop', { width: 1440, height: 1000 }, `/home/hatch/workspace/ajo-lock/docs/ui-desktop-${label}.png`));
  results.push(await runViewport(browser, 'phone390', { width: 390, height: 844 }, `/home/hatch/workspace/ajo-lock/docs/ui-phone-${label}.png`));
  results.push(await runViewport(browser, 'phone320', { width: 320, height: 700 }, `/home/hatch/workspace/ajo-lock/docs/ui-phone320-${label}.png`));
  await browser.close();
  console.log(JSON.stringify({ target, label, results }, null, 2));
  const bad = results.some(r =>
    r.initial.overflow !== 0 || r.afterRefresh.overflow !== 0 || r.errors.length || !r.initial.heading ||
    r.initial.proofRows !== 10 || r.initial.txMetric !== '53' ||
    r.initial.realmPath !== 'gno.land/r/g1q48tdud7qygundfna8ll99g54e7rp4qtzha62t/ajolock' ||
    !r.clicks[0].log.includes('Refused') || !r.clicks[9].log.includes('Released 300') ||
    r.afterRefresh.pot !== '0');
  if (bad) process.exitCode = 2;
})().catch(err => { console.error(err); process.exit(1); });
