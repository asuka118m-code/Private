// 016 アプリ画面の録画（台本4〜7行目）。recipe-app の実物を、録画用のデモ設定で動かして撮る。
// 使い方: node record.cjs <出力フォルダ> <backup.json> <時刻JSON（省略可）>
// デモ設定：VITE_SUPABASE_URL=https://demo.supabase.co でビルドし、通信はこのスクリプトが差し替える
// 感想（パートナー）はモック。リクエストは空で撮り、映像で「準備中」を重ねる（使えるようには見せない）
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [out, backup, tj] = process.argv.slice(2);
  // 区間の頭からの秒（声の実測に合わせて差し替える）
  const T = Object.assign({ open: 0.5, fb: 2.4, req: 5.1, back: 6.9, memo1: 8.6, memo2: 10.3, end: 12.4 }, tj ? JSON.parse(fs.readFileSync(tj, 'utf8')) : {});
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1170, height: 2532 }, deviceScaleFactor: 1 });
  await ctx.route('https://demo.supabase.co/**', async (r) => { const u = r.request().url();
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
  await p.goto('http://localhost:3001/'); await p.waitForTimeout(1200);
  await p.getByText('豚バラのしょうが焼き').first().evaluate((el) => el.scrollIntoView({ block: 'center' })); await p.waitForTimeout(300);
  fs.mkdirSync(out, { recursive: true });
  const cdp = await ctx.newCDPSession(p); const frames = [];
  cdp.on('Page.screencastFrame', async (f) => { const n = frames.length; fs.writeFileSync(`${out}/f${String(n).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); frames.push(f.metadata.timestamp); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2532, everyNthFrame: 1 });
  const tap = async (loc) => { const bx = await loc.boundingBox(); await p.mouse.move(bx.x + bx.width / 2, bx.y + bx.height / 2); await p.mouse.down(); await p.waitForTimeout(120); await p.mouse.up(); };
  const until = async (t) => { const w = t * 1000 - (Date.now() - start); if (w > 0) await p.waitForTimeout(w); };
  const hl = (loc, on) => loc.evaluate((el, on) => { el.style.transition = 'background .3s, box-shadow .3s'; el.style.boxShadow = on ? '0 0 0 3px #E8743B' : ''; el.style.borderRadius = on ? '8px' : ''; }, on);
  const card = async () => { const c = p.getByText('豚バラのしょうが焼き').first(); await c.evaluate((el) => el.scrollIntoView({ block: 'center' })); await p.waitForTimeout(250); return c; };
  const li = (t) => p.locator('ul.comments li', { hasText: t }).first();
  const mark = (n) => console.log(n, ((Date.now() - start) / 1000).toFixed(2));
  await p.waitForTimeout(300); const start = Date.now(); mark('start');
  // 4 感想を送ってもらえる（パートナーの感想・モック）
  await until(T.open); await tap(await card()); await p.waitForURL(/\/recipe\//); mark('open');
  await p.waitForTimeout(300); await li('美味しかった').evaluate((el) => el.scrollIntoView({ behavior: 'smooth', block: 'center' }));
  await until(T.fb); await hl(li('美味しかった'), true); mark('fb');
  // 5 リクエストは準備中（空の画面。映像で「準備中」を重ねる）
  await until(T.req); await p.goto('http://localhost:3001/?view=requests'); mark('req');
  // 6〜7 味のメモ（本人の実例の文言）
  await until(T.back); await p.goto('http://localhost:3001/'); await p.waitForTimeout(250); await tap(await card()); await p.waitForURL(/\/recipe\//); mark('back');
  await p.waitForTimeout(300); await li('醤油入れすぎた').evaluate((el) => el.scrollIntoView({ behavior: 'smooth', block: 'center' }));
  await until(T.memo1); await hl(li('少ししょっぱかったな'), true); mark('memo1');
  await until(T.memo2); await hl(li('醤油入れすぎた'), true); mark('memo2');
  await until(T.end); mark('end');
  await cdp.send('Page.stopScreencast');
  const endTs = Date.now() / 1000; const st = start / 1000; let lst = ''; let first = frames.findIndex((ts) => ts >= st); if (first > 0) first -= 1; if (first < 0) first = 0;
  frames.forEach((ts, i) => { if (i < first) return; ts = Math.max(ts, st); const next = i + 1 < frames.length ? frames[i + 1] : endTs; lst += `file 'f${String(i).padStart(5, '0')}.jpg'\nduration ${Math.max(0.001, next - ts).toFixed(3)}\n`; });
  lst += `file 'f${String(frames.length - 1).padStart(5, '0')}.jpg'\n`;
  fs.writeFileSync(`${out}/list.txt`, lst); console.log('frames', frames.length);
  await ctx.close(); await b.close();
})();
