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
  // Create a persistent context 
  const context = await chromium.launchPersistentContext('/tmp/x_persistent', {
    headless: true,
    viewport: { width: 1280, height: 720 }
  });
  
  // Add cookies to context
  await context.addCookies(cookies);
  
  const page = context.pages()[0];
  
  // Go to X home
  await page.goto('https://x.com/home', { timeout: 45000 });
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(5000);
  
  console.log('Home URL:', page.url());
  
  // Check if we're actually logged in
  const userInfo = await page.evaluate(() => {
    const avatar = document.querySelector('[data-testid="UserAvatar"]');
    return avatar ? 'Has avatar (logged in)' : 'No avatar';
  });
  console.log('User status:', userInfo);
  
  // Now try keyboard shortcut
  await page.keyboard.press('n');
  await page.waitForTimeout(5000);
  
  console.log('After N:', page.url());
  
  // Get page HTML length
  const htmlLen = await page.evaluate(() => document.body.innerHTML.length);
  console.log('HTML length:', htmlLen);
  
  // Try to find the actual tweet input using multiple methods
  const inputStatus = await page.evaluate(() => {
    const selectors = [
      '[data-testid="tweetTextInput"]',
      '.DraftEditor-editorContainer',
      '[contenteditable="true"]',
      'div[role="textbox"]',
      'textarea'
    ];
    
    for (const sel of selectors) {
      const el = document.querySelector(sel);
      if (el) {
        return { found: sel, tag: el.tagName };
      }
    }
    return { found: 'none' };
  });
  
  console.log('Input status:', JSON.stringify(inputStatus));
  
  // Try to click somewhere in the center to trigger any overlay
  await page.mouse.click(400, 300);
  await page.waitForTimeout(2000);
  
  console.log('After click:', page.url());
  
  await context.close();
})();
