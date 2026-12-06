const { chromium } = require('playwright');
(async () => {
  const out = process.argv[2];
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1170, height: 2532 }, deviceScaleFactor: 1, isMobile: false, hasTouch: false });
  await ctx.addInitScript(() => { document.addEventListener('DOMContentLoaded', () => { document.documentElement.style.zoom = '3'; const st = document.createElement('style'); st.textContent = `.scale-input, .scaled-head, .scale-fixed { width: 96px; font-size: 15px; } .ingredients.with-scale li { font-size: 15px; } .ing-edit > .row { display: grid; grid-template-columns: 58px 1fr auto; grid-template-areas: 'mark name name' 'amount amount tools'; gap: 6px; } .ing-edit .mark-select { grid-area: mark; } .ing-edit .ing-name { grid-area: name; } .ing-edit .amount { grid-area: amount; width: auto; min-width: 0; } .ing-edit .row-tools { grid-area: tools; }`; document.head.appendChild(st); }); });
  // タップした場所に丸を出す
  await ctx.addInitScript(() => {
    const show = (x, y) => { const d = document.createElement('div');
      d.style.cssText = `position:fixed;left:${x-22}px;top:${y-22}px;width:44px;height:44px;border-radius:50%;background:rgba(60,60,60,.35);border:2px solid rgba(255,255,255,.9);z-index:99999;pointer-events:none;transition:transform .45s,opacity .45s`;
      document.documentElement.appendChild(d); requestAnimationFrame(()=>{d.style.transform='scale(1.6)';d.style.opacity='0';}); setTimeout(()=>d.remove(),600); };
    window.addEventListener('pointerdown', e => show(e.clientX, e.clientY), true);
  });
  const p = await ctx.newPage();
  const fs = require('fs'); fs.mkdirSync(out, { recursive: true });
  const cdp = await ctx.newCDPSession(p); const frames = [];
  cdp.on('Page.screencastFrame', async (f) => { const n = frames.length; fs.writeFileSync(`${out}/f${String(n).padStart(5,'0')}.jpg`, Buffer.from(f.data, 'base64')); frames.push(f.metadata.timestamp); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(()=>{}); });
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2532, everyNthFrame: 1 });
  const t0 = Date.now(); const mark = (n) => console.log(n, ((Date.now()-(globalThis.__start||t0))/1000).toFixed(2));
  const tap = async (loc) => { const bx = await loc.boundingBox(); await p.mouse.move(bx.x+bx.width/2, bx.y+bx.height/2); await p.mouse.down(); await p.waitForTimeout(120); await p.mouse.up(); };
  const txt = fs.readFileSync(process.argv[3], 'utf8');
  await p.goto('http://localhost:3000/'); await p.waitForTimeout(1200);
  const until = async (t) => { const w = t*1000 - (Date.now() - globalThis.__start); if (w > 0) await p.waitForTimeout(w); };
  const hl = async (loc, on) => loc.evaluate((el, on) => { el.style.transition = 'background .3s, box-shadow .3s'; el.style.background = on ? '#FFE1C7' : ''; el.style.boxShadow = on ? '0 0 0 3px #E8743B inset' : ''; el.style.borderRadius = on ? '8px' : ''; }, on);
  globalThis.__start = Date.now(); mark('start');
  // 1 一覧（空）→ ＋
  await until(1.9); await tap(p.locator('.fab')); await p.waitForURL('**/import'); mark('import');
  // 2 テキストタブ → 貼る
  await until(3.1); await tap(p.getByRole('button', { name: /テキスト/ })); mark('texttab');
  await until(4.3); const ta = p.locator('textarea'); await tap(ta); mark('tatap'); await p.waitForTimeout(250);
  await ta.evaluate((el, v) => { const set = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set; set.call(el, v); el.dispatchEvent(new Event('input', { bubbles: true })); el.scrollTop = 0; }, txt); mark('pasted');
  // 3 レシピ名：の行を見せる（テキスト欄の中をスクロール）
  await until(5.8); await ta.evaluate(el => { el.style.background = 'linear-gradient(#FFE1C7,#FFE1C7) 0 0/100% 0 no-repeat'; });
  await until(8.3); await ta.evaluate(el => {
    const i = el.value.indexOf('レシピ名：', 5); const cs = getComputedStyle(el);
    const m = document.createElement('div'); for (const k of ['fontFamily','fontSize','lineHeight','letterSpacing','paddingLeft','paddingRight','paddingTop','borderLeftWidth','borderRightWidth','boxSizing']) m.style[k] = cs[k];
    m.style.width = el.clientWidth + 'px'; m.style.whiteSpace = 'pre-wrap'; m.style.wordBreak = 'break-word'; m.style.overflowWrap = 'break-word'; m.style.position = 'absolute'; m.style.visibility = 'hidden'; m.style.borderStyle = 'solid'; m.style.borderColor = 'transparent';
    m.textContent = el.value.slice(0, i); const mk = document.createElement('span'); mk.textContent = 'レ'; m.appendChild(mk); document.body.appendChild(m);
    const y = mk.offsetTop; m.remove(); el.focus(); el.setSelectionRange(i, i + 5);
    el.scrollTo({ top: Math.max(0, y - el.clientHeight * 0.35), behavior: 'smooth' }); }); mark('sep2');
  // 4 整えて取り込む
  await until(12.4); await tap(p.getByRole('button', { name: '整えて取り込む' })); mark('run');
  // 5 2件
  await until(13.0); mark('preview');
  // 6 材料がわかれている（1件目の材料をなぞる）
  await until(14.3); const ul = p.locator('.ingredients.mini').first(); await hl(ul, true);
  await until(16.4); await hl(ul, false);
  // 7 まとめて登録 → 一覧
  await until(16.9); await tap(p.getByRole('button', { name: /まとめて登録/ })); mark('saved');
  // 8 ピカタを開いて A/B
  await until(17.5); await tap(p.getByText('豚肉の青のりチーズピカタ').first()); mark('card'); await p.waitForURL(/\/recipe\//); await p.waitForTimeout(250);
  await p.mouse.wheel(0, 1150); mark('detail');
  // 9 作り方の A/B
  await until(20.5); await p.mouse.wheel(0, 1500); mark('steps');
  // 10 一覧へ戻る
  await until(24.8); await p.mouse.wheel(0, -6000); await p.waitForTimeout(80); await tap(p.getByText('一覧', { exact: false }).first()); mark('list');
  await until(28.8);
  mark('end');
  await cdp.send('Page.stopScreencast');
  // ffmpeg concat 用リスト（最後のフレームを末尾まで伸ばす）
  const endTs = Date.now()/1000; let lst = ''; const st = globalThis.__start/1000; let first = frames.findIndex(ts => ts >= st); if (first > 0) first -= 1; if (first < 0) first = 0;
  frames.forEach((ts, i) => { if (i < first) return; ts = Math.max(ts, st); const next = i+1 < frames.length ? frames[i+1] : endTs; lst += `file 'f${String(i).padStart(5,'0')}.jpg'\nduration ${Math.max(0.001, next-ts).toFixed(3)}\n`; });
  lst += `file 'f${String(frames.length-1).padStart(5,'0')}.jpg'\n`;
  fs.writeFileSync(`${out}/list.txt`, lst); console.log('frames', frames.length, 'first', frames[0]);
  await ctx.close(); await b.close();
})();
