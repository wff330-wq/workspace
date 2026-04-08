const { chromium } = require('playwright');
const fs = require('fs');

const cookieText = fs.readFileSync('x_cookies.txt', 'utf8');
const lines = cookieText.split('\n').filter(l => l.trim() && !l.startsWith('#'));

const cookies = [];
for (const line of lines) {
  const parts = line.split('\t');
  if (parts.length >= 7) {
    cookies.push({
      domain: parts[0].startsWith('.') ? parts[0] : '.' + parts[0],
      path: parts[2],
      secure: parts[3] === 'TRUE',
      expires: parseInt(parts[4]),
      name: parts[5],
      value: decodeURIComponent(parts[6].replace(/\s/g, ''))
    });
  }
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
  });
  
  await context.addCookies(cookies);
  const page = await context.newPage();
  
  await page.goto('https://x.com/compose/post', { timeout: 30000 });
  await page.waitForTimeout(8000);
  
  console.log('URL:', page.url());
  
  // Try different selectors
  const selectors = [
    '[data-testid="tweetTextInput"]',
    '[contenteditable="true"].public-DraftEditor-content',
    '.DraftEditor-content',
    'div[role="textbox"]'
  ];
  
  for (const sel of selectors) {
    const el = await page.$(sel);
    if (el) {
      console.log('Found:', sel);
      try {
        await el.click();
        await page.waitForTimeout(1000);
        await page.keyboard.type('Hello from OpenClaw! 🦞', { delay: 30 });
        console.log('Typed!');
      } catch(e) {
        console.log('Error:', e.message);
      }
      break;
    }
  }
  
  await page.waitForTimeout(2000);
  
  // Click post button
  const postBtn = await page.locator('[data-testid="tweetButton"]');
  if (await postBtn.isVisible()) {
    console.log('Post button visible, clicking...');
    await postBtn.click();
    await page.waitForTimeout(3000);
  }
  
  console.log('Final URL:', page.url());
  
  await browser.close();
})();
