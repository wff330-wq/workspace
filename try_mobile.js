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
  // Use iPhone viewport
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1',
    viewport: { width: 390, height: 844 },
    isMobile: true,
    hasTouch: true
  });
  
  await context.addCookies(cookies);
  const page = await context.newPage();
  
  await page.goto('https://x.com', { timeout: 30000 });
  await page.waitForTimeout(8000);
  
  console.log('URL:', page.url());
  
  // Look for "What is happening" or compose
  const bodyText = await page.evaluate(() => document.body.innerText.substring(0, 500));
  console.log('Body:', bodyText);
  
  await browser.close();
})();
