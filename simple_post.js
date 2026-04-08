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
  const context = await browser.newContext();
  
  await context.addCookies(cookies);
  const page = await context.newPage();
  
  // Simple navigation
  await page.goto('https://x.com/home');
  await page.waitForTimeout(10000);
  
  console.log('URL:', page.url());
  
  // Press N for new tweet
  await page.keyboard.press('n');
  await page.waitForTimeout(5000);
  
  console.log('After N:', page.url());
  
  // Type something
  await page.keyboard.type('Test 123 🦞');
  await page.waitForTimeout(3000);
  
  console.log('After typing URL:', page.url());
  
  // Try to find post button
  const btnInfo = await page.evaluate(() => {
    const btns = document.querySelectorAll('button');
    for (const btn of btns) {
      if (btn.innerText === 'Post' || btn.getAttribute('data-testid') === 'tweetButton') {
        return { text: btn.innerText, disabled: btn.disabled, testid: btn.getAttribute('data-testid') };
      }
    }
    return { found: 'no post button' };
  });
  
  console.log('Button info:', JSON.stringify(btnInfo));
  
  await browser.close();
})();
