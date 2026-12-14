// Renders tools/og.html to src/assets/img/og.png (1200x630).
// Usage: python -m http.server 8765 --directory docs   (in one terminal, after copying tools/og.html to docs/)
//        node tools/og.js
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await page.goto('http://localhost:8765/og.html');
  await page.waitForTimeout(1500);
  await page.screenshot({ path: 'src/assets/img/og.png' });
  await browser.close();
})();
