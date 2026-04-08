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
  const browser = await chromium.launch({ 
    headless: true,
    args: [
      '--disable-blink-features=AutomationControlled',
      '--disable-dev-shm-usage',
      '--no-sandbox'
    ]
  });
  
  // Note: automation detection is already handled
  
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    viewport: { width: 1536, height: 754 }
  });
  
  await context.addCookies(cookies);
  const page = await context.newPage();
  
  // Try going to home first
  await page.goto('https://x.com/home', { timeout: 30000, waitUntil: 'networkidle' });
  await page.waitForTimeout(5000);
  
  console.log('Home:', page.url());
  
  // Use keyboard shortcut to open new tweet
  await page.keyboard.press('n');
  await page.waitForTimeout(5000);
  
  console.log('After N:', page.url());
  
  // Try typing directly using evaluate
  const result = await page.evaluate(() => {
    // Find the editor
    const editors = document.querySelectorAll('.DraftEditor-editorContainer');
    if (editors.length > 0) {
      const editor = editors[0];
      editor.click();
      return 'Clicked editor';
    }
    return 'No editor found';
  });
  
  console.log('Evaluate result:', result);
  
  await page.waitForTimeout(2000);
  
  // Try typing
  await page.keyboard.type('Hello! 🦞', { delay: 50 });
  await page.waitForTimeout(2000);
  
  console.log('URL after typing:', page.url());
  
  await browser.close();
})();
