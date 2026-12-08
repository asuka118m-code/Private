// 012 アプリ画面の録画（台本7〜10行目）。recipe-app の実物を、録画用のデモ設定で動かして撮る。
// 使い方: node record.cjs <出力フォルダ> <backup.json> <時刻JSON（省略可）>
// デモ設定：VITE_SUPABASE_URL=https://demo.supabase.co でビルドし、通信はこのスクリプトが差し替える（感想・リクエストはモック）
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [out, backup, tj] = process.argv.slice(2);
  // 区間の頭からの秒（声の実測に合わせて差し替える）
  const T = Object.assign({ url: 0, shot: 0.9, text: 1.8, list: 2.7, open: 4.4, fam: 5.2, req: 7.0, back: 8.8, memo: 9.6, end: 12.7 }, tj ? JSON.parse(fs.readFileSync(tj, 'utf8')) : {});
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1170, height: 2532 }, deviceScaleFactor: 1 });
  const reqs = [
    { id: 'q1', author: '家族', text: 'これ食べたい！', recipe_id: 'r1', url: null, done: false, accepted_recipe_id: null, created_at: '2026-12-07T10:00:00Z' },
    { id: 'q2', author: '友達', text: 'からあげ', recipe_id: null, url: null, done: false, accepted_recipe_id: null, created_at: '2026-12-06T10:00:00Z' }];
  await ctx.route('https://demo.supabase.co/**', async (r) => { const u = r.request().url();
    if (u.includes('/rest/v1/requests')) return r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(reqs) });
    if (u.includes('/rest/v1/profiles')) return r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([{ name: 'わたし' }]) });
    if (u.includes('/rest/v1/') || u.includes('/storage/')) return r.fulfill({ status: 200, contentType: 'application/json', body: '[]' });
    return r.fulfill({ status: 401, contentType: 'application/json', body: '{}' }); });
  await ctx.addInitScript(() => { const exp = Math.floor(Date.now() / 1000) + 86400 * 30;
    localStorage.setItem('sb-demo-auth-token', JSON.stringify({ access_token: 'x.eyJzdWIiOiJ1MSJ9.y', token_type: 'bearer', expires_in: 2592000, expires_at: exp, refresh_token: 'r', user: { id: 'u1', aud: 'authenticated', role: 'authenticated', email: 'demo@example.com', app_metadata: {}, user_metadata: {}, created_at: '2026-01-01T00:00:00Z' } })); });
  await ctx.addInitScript(() => { document.addEventListener('DOMContentLoaded', () => { document.documentElement.style.zoom = '3'; }); });
  await ctx.addInitScript(() => { const show = (x, y) => { const d = document.createElement('div');
      d.style.cssText = `position:fixed;left:${x / 3 - 22}px;top:${y / 3 - 22}px;width:44px;height:44px;border-radius:50%;background:rgba(60,60,60,.35);border:2px solid rgba(255,255,255,.9);z-index:99999;pointer-events:none;transition:transform .45s,opacity .45s`;
      document.documentElement.appendChild(d); requestAnimationFrame(() => { d.style.transform = 'scale(1.6)'; d.style.opacity = '0'; }); setTimeout(() => d.remove(), 600); };
    window.addEventListener('pointerdown', (e) => show(e.clientX, e.clientY), true); });
  const p = await ctx.newPage();
  // 準備（録画しない）：本人の料理6品をバックアップから入れる
  await p.goto('http://localhost:3001/settings'); await p.waitForTimeout(800);
  await p.locator('input[type=file][accept*=json]').setInputFiles(backup); await p.waitForTimeout(1500);
  await p.goto('http://localhost:3001/import'); await p.waitForTimeout(1200);
  fs.mkdirSync(out, { recursive: true });
  const cdp = await ctx.newCDPSession(p); const frames = [];
  cdp.on('Page.screencastFrame', async (f) => { const n = frames.length; fs.writeFileSync(`${out}/f${String(n).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); frames.push(f.metadata.timestamp); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2532, everyNthFrame: 1 });
  const tap = async (loc) => { const bx = await loc.boundingBox(); await p.mouse.move(bx.x + bx.width / 2, bx.y + bx.height / 2); await p.mouse.down(); await p.waitForTimeout(120); await p.mouse.up(); };
  const until = async (t) => { const w = t * 1000 - (Date.now() - start); if (w > 0) await p.waitForTimeout(w); };
  const hl = (loc, on) => loc.evaluate((el, on) => { el.style.transition = 'background .3s, box-shadow .3s'; el.style.boxShadow = on ? '0 0 0 3px #E8743B' : ''; el.style.borderRadius = on ? '8px' : ''; }, on);
  const mark = (n) => console.log(n, ((Date.now() - start) / 1000).toFixed(2));
  await p.waitForTimeout(300); const start = Date.now(); mark('start');
  // 7 URLもスクショも、すぐ保存
  await until(T.shot); await tap(p.getByRole('button', { name: /スクショ/ })); mark('shot');
  await until(T.text); await tap(p.getByRole('button', { name: /テキスト/ })); mark('text');
  // 8 作った料理も、レシピに（一覧：作った○回）
  await until(T.list); await tap(p.getByText('戻る').first()); await p.waitForURL('http://localhost:3001/'); mark('list');
  await p.waitForTimeout(300); await p.mouse.wheel(0, 900); 
  // 9 感想やリクエスト
  await until(T.open); await tap(p.getByText('豚バラのしょうが焼き').first()); await p.waitForURL(/\/recipe\//); mark('open');
  await p.waitForTimeout(200); const fam = p.locator('text=生姜がきいてて美味しかった').first();
  await fam.evaluate((el) => el.scrollIntoView({ behavior: 'smooth', block: 'center' }));
  await until(T.fam); const famBox = fam.locator('xpath=..'); await hl(famBox, true); mark('fam');
  await until(T.req); await p.goto('http://localhost:3001/?view=requests'); mark('req');
  // 10 お母さんの味（自分の味メモ）
  await until(T.back); await tap(p.getByText('豚バラのしょうが焼き').first()); await p.waitForURL(/\/recipe\//); mark('back');
  await p.waitForTimeout(200); const memo = p.locator('text=生姜チューブ1/4本で正解').first();
  await memo.evaluate((el) => el.scrollIntoView({ behavior: 'smooth', block: 'center' }));
  await until(T.memo); await hl(memo.locator('xpath=..'), true); mark('memo');
  await until(T.end); mark('end');
  await cdp.send('Page.stopScreencast');
  const endTs = Date.now() / 1000; const st = start / 1000; let lst = ''; let first = frames.findIndex((ts) => ts >= st); if (first > 0) first -= 1; if (first < 0) first = 0;
  frames.forEach((ts, i) => { if (i < first) return; ts = Math.max(ts, st); const next = i + 1 < frames.length ? frames[i + 1] : endTs; lst += `file 'f${String(i).padStart(5, '0')}.jpg'\nduration ${Math.max(0.001, next - ts).toFixed(3)}\n`; });
  lst += `file 'f${String(frames.length - 1).padStart(5, '0')}.jpg'\n`;
  fs.writeFileSync(`${out}/list.txt`, lst); console.log('frames', frames.length);
  await ctx.close(); await b.close();
})();
