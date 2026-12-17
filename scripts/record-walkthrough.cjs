const { chromium } = require('/home/hatch/workspace/wagmi-fork/node_modules/playwright');
const fs = require('fs');

(async () => {
  const outDir = '/home/hatch/workspace/ajo-lock/demo-video/raw-redesign';
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({
    executablePath: '/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome',
    args: ['--no-sandbox'],
  });
  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 },
    recordVideo: { dir: outDir, size: { width: 1280, height: 720 } },
  });
  const page = await context.newPage();
  await page.goto('file:///home/hatch/workspace/ajo-lock/web/index.html', { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(900);
  await page.evaluate(() => {
    const cursor = document.createElement('div');
    cursor.id = 'video-cursor';
    cursor.style.cssText = 'position:fixed;left:0;top:0;width:18px;height:18px;border-radius:50%;background:#b8f34d;border:3px solid #090b0a;box-shadow:0 0 0 2px rgba(184,243,77,.75),0 8px 24px rgba(0,0,0,.45);z-index:99999;pointer-events:none;transform:translate(-50%,-50%)';
    document.body.appendChild(cursor);
    window.addEventListener('mousemove', e => { cursor.style.left = e.clientX + 'px'; cursor.style.top = e.clientY + 'px'; }, true);
    window.addEventListener('mousedown', e => {
      const ring = document.createElement('div');
      ring.style.cssText = `position:fixed;left:${e.clientX}px;top:${e.clientY}px;width:18px;height:18px;border-radius:50%;border:3px solid #b8f34d;z-index:99998;pointer-events:none;transform:translate(-50%,-50%);transition:all .55s ease;opacity:1`;
      document.body.appendChild(ring);
      requestAnimationFrame(() => { ring.style.width = '58px'; ring.style.height = '58px'; ring.style.opacity = '0'; });
      setTimeout(() => ring.remove(), 650);
    }, true);
  });

  async function pause(ms) { await page.waitForTimeout(ms); }
  async function moveTo(selector) {
    const box = await page.locator(selector).boundingBox();
    if (box) await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2, { steps: 28 });
  }
  async function scrollTo(selector, offset = 90) {
    await page.evaluate(({ selector, offset }) => {
      const el = document.querySelector(selector);
      const y = el.getBoundingClientRect().top + window.scrollY - offset;
      window.scrollTo({ top: y, behavior: 'smooth' });
    }, { selector, offset });
    await pause(1250);
  }
  async function click(selector, wait = 1900) {
    await page.locator(selector).scrollIntoViewIfNeeded();
    await pause(450);
    await moveTo(selector);
    await pause(350);
    await page.mouse.down();
    await pause(120);
    await page.mouse.up();
    await pause(wait);
  }

  await page.mouse.move(850, 330, { steps: 30 });
  await pause(3600);
  await scrollTo('#judge', 80);
  await pause(2600);
  await scrollTo('#lab', 80);
  await pause(2200);
  await click('[data-cheat="early"]', 2300);
  await click('[data-cheat="reorder"]', 2100);
  await click('[data-cheat="redirect"]', 2300);
  await click('#payNext', 1500);
  await click('#payNext', 1500);
  await click('#payNext', 1900);
  await click('#releasePot', 2600);
  await click('[data-cheat="double"]', 2500);
  await scrollTo('#live', 80);
  await pause(3600);
  await scrollTo('#proof', 80);
  await pause(3600);
  await page.evaluate(() => window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' }));
  await pause(3800);

  const video = page.video();
  await context.close();
  await browser.close();
  const path = await video.path();
  fs.copyFileSync(path, '/home/hatch/workspace/ajo-lock/demo-video/raw-redesign/walkthrough.webm');
  console.log(path);
})().catch(err => { console.error(err); process.exit(1); });
