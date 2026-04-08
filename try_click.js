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
    args: ['--disable-web-security']  // Try to bypass some restrictions
  });
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
  });
  
  await context.addCookies(cookies);
  const page = await context.newPage();
  
  // First go to home
  await page.goto('https://x.com/home', { timeout: 30000 });
  await page.waitForTimeout(5000);
  
  console.log('Home URL:', page.url());
  
  // Click the new tweet button in sidebar
  const newTweetBtn = await page.$('[data-testid="SideNav_NewTweet_Button"]');
  if (newTweetBtn) {
    console.log('Clicking new tweet button...');
    await newTweetBtn.click();
    await page.waitForTimeout(5000);
  }
  
  console.log('After click URL:', page.url());
  
  // Now try to find the editor
  const editorInfo = await page.evaluate(() => {
    // Look for DraftJS editor
    const editor = document.querySelector('.DraftEditor-editorContainer');
    if (editor) return 'Found DraftJS editor container';
    
    // Look for any contenteditable
    const ce = document.querySelector('[contenteditable="true"]');
    if (ce) return 'Found contenteditable: ' + ce.className?.substring(0, 50);
    
    // Look for textarea or input
    const input = document.querySelector('input[placeholder*="What"], textarea');
    if (input) return 'Found input/textarea: ' + input.placeholder;
    
    return 'No editor found';
  });
  
  console.log('Editor status:', editorInfo);
  
  await browser.close();
})();
