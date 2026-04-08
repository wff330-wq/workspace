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
  await page.waitForTimeout(10000);
  
  // Get elements inside primaryColumn
  const elements = await page.evaluate(() => {
    const col = document.querySelector('[data-testid="primaryColumn"]');
    if (!col) return 'No primaryColumn found';
    
    const all = col.querySelectorAll('*');
    const interesting = [];
    for (let el of all) {
      const testid = el.getAttribute('data-testid');
      const role = el.getAttribute('role');
      const contenteditable = el.getAttribute('contenteditable');
      const tag = el.tagName;
      const id = el.id;
      if (testid || role === 'textbox' || contenteditable || tag === 'INPUT' || tag === 'TEXTAREA') {
        interesting.push({
          tag,
          testid,
          role,
          contenteditable,
          id: id?.substring(0, 30),
          class: el.className?.substring(0, 40)
        });
      }
    }
    return interesting.slice(0, 30);
  });
  
  console.log('Elements in primaryColumn:', JSON.stringify(elements, null, 2));
  
  await browser.close();
})();
