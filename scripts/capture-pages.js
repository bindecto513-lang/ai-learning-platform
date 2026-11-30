import { spawn } from 'node:child_process';
import fs from 'node:fs/promises';
import path from 'node:path';

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'D:\\ai-learning-platform 2.0\\.chrome-tmp';
const token = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6Miwicm9sZSI6InN0dWRlbnQiLCJpYXQiOjE3OTM2MDI0NTAsImV4cCI6MTc5NDIwNzI1MH0.8SnQFIx7HE3Tqs7_cModhWXxCn2dq3rKSyeSMtm7DbU';

const chrome = spawn(chromePath, [
  '--headless=new',
  '--remote-debugging-port=9222',
  `--user-data-dir=${userDataDir}`,
  '--window-size=1400,900',
  '--no-first-run',
  '--disable-gpu',
]);

// Wait 2s for chrome
await new Promise(r => setTimeout(r, 2000));

async function getWsUrl() {
  const res = await fetch('http://127.0.0.1:9222/json/new', { method: 'PUT' });
  const data = await res.json();
  return data.webSocketDebuggerUrl;
}

try {
  const wsUrl = await getWsUrl();
  const ws = new WebSocket(wsUrl);

  let msgId = 1;
  const pending = new Map();

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.id && pending.has(data.id)) {
      const { resolve, reject } = pending.get(data.id);
      pending.delete(data.id);
      if (data.error) reject(data.error);
      else resolve(data.result);
    }
  };

  await new Promise((resolve) => ws.onopen = resolve);

  function send(method, params = {}) {
    const id = msgId++;
    return new Promise((resolve, reject) => {
      pending.set(id, { resolve, reject });
      ws.send(JSON.stringify({ id, method, params }));
    });
  }

  await send('Page.enable');
  await send('Network.enable');

  // Go to root first to set localStorage
  await send('Page.navigate', { url: 'http://localhost:5173/' });
  await new Promise(r => setTimeout(r, 1500));

  await send('Runtime.evaluate', {
    expression: `
      localStorage.setItem('token', '${token}');
      localStorage.setItem('user', JSON.stringify({ user_id: 2, username: 'KhangNgo', email: '23004262@st.vlute.edu.vn', role: 'student' }));
      sessionStorage.setItem('byte_cpp_session_unlock_all', 'true');
    `
  });

  // Navigate to chapters
  console.log('Navigating to chapters...');
  await send('Page.navigate', { url: 'http://localhost:5173/chapters' });
  await new Promise(r => setTimeout(r, 3000));

  const chaptersShot = await send('Page.captureScreenshot', { format: 'png' });
  await fs.writeFile('D:\\ai-learning-platform 2.0\\docs\\screenshots\\02b_frontend_chapters_list.png', Buffer.from(chaptersShot.data, 'base64'));
  console.log('Saved 02b_frontend_chapters_list.png');

  // Navigate to lesson 1
  console.log('Navigating to lesson 1...');
  await send('Page.navigate', { url: 'http://localhost:5173/lesson/1' });
  await new Promise(r => setTimeout(r, 6000));

  const lessonShot = await send('Page.captureScreenshot', { format: 'png' });
  await fs.writeFile('D:\\ai-learning-platform 2.0\\docs\\screenshots\\02c_frontend_lesson_view.png', Buffer.from(lessonShot.data, 'base64'));
  console.log('Saved 02c_frontend_lesson_view.png');

  // Navigate to dashboard
  console.log('Navigating to dashboard...');
  await send('Page.navigate', { url: 'http://localhost:5173/dashboard' });
  await new Promise(r => setTimeout(r, 4000));

  const dashShot = await send('Page.captureScreenshot', { format: 'png' });
  await fs.writeFile('D:\\ai-learning-platform 2.0\\docs\\screenshots\\02d_frontend_dashboard.png', Buffer.from(dashShot.data, 'base64'));
  console.log('Saved 02d_frontend_dashboard.png');

  ws.close();
} catch (err) {
  console.error('Lỗi capture:', err);
} finally {
  chrome.kill();
  try {
    await fs.rm(userDataDir, { recursive: true, force: true });
  } catch {}
}