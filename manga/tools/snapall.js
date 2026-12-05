const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 700, height: 1000 }, deviceScaleFactor: +process.argv[3] });
 await p.goto('file://' + process.argv[2]); await p.waitForTimeout(800);
 const pages = await p.locator('section.page').all(); let i = 0;
 for (const pg of pages) await pg.screenshot({ path: process.argv[4] + '/page-' + String(i++).padStart(2, '0') + '.png' });
 await b.close(); })();
