import { Clapperboard, ClipboardPaste, FileText, Image as ImageIcon, Link2, ChevronLeft } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { aiStatus, fetchRemoteImage, findUrl, importFromImages, importFromText, importFromUrl, importFromVideoFrames, type ImportResult } from "../lib/api";
import { extractFrames } from "../lib/videoFrames";
import { clearPendingRequest, getPendingRequest, requestMemo, setDraft } from "../lib/draft";
import { getSelectedCategory, listCategories, saveDraftAsRecipe } from "../lib/db";
import type { RecipeDraft } from "../lib/types";
import { ImagePicker } from "../components/ImagePicker";
import { StoredImage } from "../components/StoredImage";

type Tab = "url" | "image" | "video" | "text";

const TEMPLATE = `レシピ名：肉じゃが
材料（2人分）
じゃがいも 2個
牛肉 150g
醤油 大さじ2
作り方
1. じゃがいもを切る
2. 牛肉を炒め、じゃがいもを加えて煮る

レシピ名：卵スープ
材料
卵 1個
水 300ml
作り方
1. 水を沸かす
2. 溶き卵を回し入れる`;

/** 端末の「共有」から渡されたデータを取り出す（service worker が保存） */
async function takeSharedInbox() {
  if (!("caches" in window)) return null;
  const cache = await caches.open("share-inbox");
  const meta = await cache.match("/share-inbox/meta");
  if (!meta) return null;
  const data = (await meta.json()) as { title: string; text: string; url: string };
  const count = Number(await (await cache.match("/share-inbox/count"))?.text()) || 0;
  const files: Blob[] = [];
  for (let i = 0; i < count; i++) {
    const r = await cache.match(`/share-inbox/file-${i}`);
    if (r) files.push(await r.blob());
  }
  await caches.delete("share-inbox");
  return { ...data, files };
}

export function ImportPage() {
  const nav = useNavigate();
  const [params] = useSearchParams();
  const [tab, setTab] = useState<Tab>("url");
  const [url, setUrl] = useState("");
  const [text, setText] = useState("");
  const [images, setImages] = useState<Blob[]>([]);
  const [video, setVideo] = useState<File | null>(null);
  const [videoNote, setVideoNote] = useState(""); // 動画のキャプション・URL（あれば）
  const [progress, setProgress] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [ai, setAi] = useState<boolean | null>(null);
  const [useAi, setUseAi] = useState(false);
  const [preview, setPreview] = useState<(RecipeDraft & { checked: boolean })[] | null>(null);
  const autoRan = useRef(false);
  const canPaste = typeof navigator !== "undefined" && !!navigator.clipboard?.readText;
  // ショートカットから来たのにURLが空だった
  const emptyShare = params.get("auto") === "1" && !params.get("url");

  async function pasteAndRead() {
    setError("");
    try {
      const t = await navigator.clipboard.readText();
      const u = findUrl(t);
      if (!u) { setError("コピーされた中にURLが見つかりませんでした。Instagramなどで「リンクをコピー」してから押してください"); return; }
      setTab("url");
      setUrl(u);
      runUrl(u);
    } catch {
      setError("貼り付けが許可されませんでした。URL欄を長押しして「ペースト」してください");
    }
  }

  useEffect(() => { aiStatus().then(setAi); }, []);

  // 「OK、レシピにする」から来た場合：参考URLから自動で読み取る
  const [req] = useState(() => (params.get("fromRequest") ? getPendingRequest() : null));
  useEffect(() => {
    if (!req?.url || autoRan.current) return;
    autoRan.current = true;
    setUrl(req.url);
    setTab("url");
    runUrl(req.url);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [req]);

  function manualFromRequest() {
    if (!req) return;
    setDraft({
      title: req.text, servings: "", ingredients: [], steps: [], sourceUrl: req.url ?? "", sourceImages: [],
      memo: requestMemo(req), fromRequest: { id: req.id, author: req.author, kind: req.kind },
    });
    clearPendingRequest();
    nav("/new");
  }

  // 共有シート / ?url= ?text= から来た場合
  useEffect(() => {
    (async () => {
      const shared = params.get("shared") ? await takeSharedInbox() : null;
      const sUrl = shared?.url || params.get("url") || findUrl(shared?.text || params.get("text") || "");
      const sText = [shared?.title, shared?.text || params.get("text")].filter(Boolean).join("\n");
      if (shared?.files.length) { setImages(shared.files); setTab("image"); }
      else if (sUrl) {
        setUrl(sUrl); setTab("url");
        // ショートカット・共有から来た時は、自動で読み取りを始める
        if ((params.get("auto") || shared) && !autoRan.current) { autoRan.current = true; runUrl(sUrl); }
      }
      else if (sText) { setText(sText); setTab("text"); }
    })();
  }, [params]);

  async function finish(result: ImportResult, sourceImages: Blob[], sourceUrl: string) {
    const imgs = [...sourceImages];
    if (result.imageUrl) {
      const b = await fetchRemoteImage(result.imageUrl);
      if (b) imgs.unshift(b);
    }
    // スクショから複数のレシピを読んだ時は、それぞれのレシピが載っている画像だけを付ける
    const perRecipe = result.recipes.length > 1 && !result.imageUrl && result.recipes.some((r) => r.imageIndexes?.length);
    const imagesFor = (r: ImportResult["recipes"][number]) =>
      perRecipe ? (r.imageIndexes ?? []).map((i) => sourceImages[i]).filter(Boolean) : imgs;
    const sel = getSelectedCategory();
    const categoryIds = sel && (await listCategories()).some((c) => c.id === sel) ? [sel] : [];
    const drafts: RecipeDraft[] = result.recipes.map((r) => ({
      categoryIds,
      title: r.title || req?.text || "",
      memo: [req ? requestMemo(req) : "", r.memo ?? ""].filter(Boolean).join("\n"),
      ...(req ? { fromRequest: { id: req.id, author: req.author, kind: req.kind } } : {}),
      servings: r.servings || "",
      ingredients: (r.ingredients ?? []).map((i) => (i.mark ? i : { name: i.name, amount: i.amount })),
      steps: r.steps ?? [],
      sourceUrl,
      sourceImages: imagesFor(r),
    }));
    if (drafts.length === 0) throw new Error("レシピを読み取れませんでした。「材料」「作り方」の見出しがあるか確認してください。");
    if (drafts.length === 1 || req) {
      setDraft(drafts[0]);
      clearPendingRequest();
      return nav("/new");
    }
    setPreview(drafts.map((d) => ({ ...d, checked: true })));
  }

  async function saveAll() {
    if (!preview) return;
    setBusy(true);
    try {
      for (const d of preview.filter((p) => p.checked)) await saveDraftAsRecipe(d);
      nav("/");
    } finally {
      setBusy(false);
    }
  }

  async function runUrl(raw: string) {
    setBusy(true);
    setError("");
    try {
      const u = findUrl(raw) || raw.trim();
      await finish(await importFromUrl(u), [], u);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  async function run() {
    if (tab === "url") return runUrl(url);
    setBusy(true);
    setError("");
    try {
      if (tab === "image") {
        await finish(await importFromImages(images), images, "");
      } else if (tab === "video" && video) {
        setProgress("動画から画面を切り出しています…");
        const frames = await extractFrames(video, { onProgress: (d, t) => setProgress(`動画から画面を切り出しています… ${d}/${t}`) });
        setProgress(`${frames.length}枚の画面をAIで読んでいます…`);
        const result = await importFromVideoFrames(frames, videoNote.trim());
        // 最後の画面（完成した料理が映ることが多い）を参考画像として残す
        await finish(result, frames.slice(-1), findUrl(videoNote));
      } else {
        // 外国語のテキストは、AIが使えればAIで読んで日本語に翻訳する
        const foreign = ai === true && !/[ぁ-んァ-ヶ]/.test(text);
        await finish(await importFromText(text, useAi || foreign ? "ai" : "rule"), [], "");
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
      setProgress("");
    }
  }

  function manualWithImages() {
    setDraft({ title: "", servings: "", ingredients: [], steps: [], sourceUrl: findUrl(url) || findUrl(text), sourceImages: images });
    nav("/new");
  }

  if (preview) {
    const n = preview.filter((p) => p.checked).length;
    return (
      <div className="page">
        <header className="topbar">
          <button className="link back" onClick={() => setPreview(null)}><ChevronLeft />戻る</button>
          <h1>{preview.length}件のレシピが見つかりました</h1>
        </header>
        <p className="hint">登録するレシピを選んでください。登録後も個別に編集できます。</p>
        {preview.map((d, i) => (
          <section key={i} className={`panel preview ${d.checked ? "" : "off"}`}>
            <label className="check">
              <input type="checkbox" checked={d.checked}
                onChange={(e) => setPreview((p) => p!.map((x, j) => (j === i ? { ...x, checked: e.target.checked } : x)))} />
              <b>{d.title || "（無題）"}</b>{d.servings && <span className="hint small">　{d.servings}</span>}
            </label>
            <div className="hint small">材料 {d.ingredients.length}品・手順 {d.steps.length}つ</div>
            <ul className="ingredients mini">
              {d.ingredients.slice(0, 6).map((x, k) => <li key={k}><span className="name">{x.name}</span><span className="dots" /><span className="amount">{x.amount}</span></li>)}
              {d.ingredients.length > 6 && <li className="hint small">…ほか{d.ingredients.length - 6}品</li>}
            </ul>
          </section>
        ))}
        <button className="btn primary wide" disabled={!n || busy} onClick={saveAll}>{busy ? "登録中…" : `${n}件をまとめて登録`}</button>
      </div>
    );
  }

  const canRun = tab === "url" ? !!url.trim() : tab === "image" ? images.length > 0 : tab === "video" ? !!video : !!text.trim();

  return (
    <div className="page">
      <header className="topbar">
        <Link to="/" className="back"><ChevronLeft />戻る</Link>
        <h1>レシピを追加</h1>
      </header>
      {req && (
        <div className="notice request-notice">
          {req.kind === "inbox" ? "🔖 あとで登録に保存したものをレシピにします" : `🙋 ${req.author}さんのリクエスト${req.text ? `「${req.text}」` : ""}をレシピにします`}
          {req.url ? "。参考URLから読み取っています…" : ""}
        </div>
      )}

      <div className="tabs">
        <button className={tab === "url" ? "on" : ""} onClick={() => setTab("url")}><Link2 />URL</button>
        <button className={tab === "image" ? "on" : ""} onClick={() => setTab("image")}><ImageIcon />スクショ</button>
        <button className={tab === "video" ? "on" : ""} onClick={() => setTab("video")}><Clapperboard />動画</button>
        <button className={tab === "text" ? "on" : ""} onClick={() => setTab("text")}><FileText />テキスト</button>
      </div>

      <section className="panel">
        {tab === "url" && (
          <>
            <p className="hint">レシピサイトやSNS投稿のURLを貼り付けてください。</p>
            {emptyShare && !url && (
              <div className="notice">共有からURLを受け取れませんでした。Instagramなどで「リンクをコピー」してから、下の「貼り付けて読み取る」ボタンを押してください。</div>
            )}
            {canPaste && (
              <button className="btn primary wide paste-btn" disabled={busy} onClick={pasteAndRead}><ClipboardPaste />リンクを貼り付けて読み取る</button>
            )}
            <input className="input" type="url" inputMode="url" placeholder="https://..." value={url} onChange={(e) => setUrl(e.target.value)} />
          </>
        )}
        {tab === "image" && (
          <>
            <p className="hint">
              レシピのスクリーンショットを選んでください（複数枚OK）。画像は「参考」としてレシピと一緒に保存されます。
              {ai === false && <><br /><b>※ 自動読み取りにはAI設定が必要です。未設定の場合は画像を添付して手入力できます。</b></>}
            </p>
            <ImagePicker label="画像を選ぶ" onPick={(b) => setImages((p) => [...p, ...b])} />
            <div className="thumbs">
              {images.map((b, i) => (
                <div key={i} className="thumb">
                  <StoredImage blob={b} />
                  <button className="x" onClick={() => setImages((p) => p.filter((_, j) => j !== i))}>×</button>
                </div>
              ))}
            </div>
          </>
        )}
        {tab === "video" && (
          <>
            <p className="hint">
              保存したレシピ動画（または画面収録）を選んでください。動画はこの端末の中で数秒ごとの画面に切り出され、画面に出ている文字（材料・分量・手順）をAIが読み取ります。動画そのものは送信・保存されません。
              {ai === false && <><br /><b>※ 動画の読み取りにはAI設定が必要です。</b></>}
            </p>
            <label className="btn">
              {video ? "別の動画を選ぶ" : "動画を選ぶ"}
              <input type="file" accept="video/*" hidden onChange={(e) => { setVideo(e.target.files?.[0] ?? null); e.target.value = ""; }} />
            </label>
            {video && <p className="hint">🎬 {video.name || "動画"}（{(video.size / 1024 / 1024).toFixed(1)}MB）</p>}
            <textarea className="input" rows={3} placeholder="キャプションや投稿のURL（あれば。一緒に読むと精度が上がります）" value={videoNote} onChange={(e) => setVideoNote(e.target.value)} />
          </>
        )}
        {tab === "text" && (
          <>
            <p className="hint">
              InstagramやX、YouTubeの説明欄、メモなどのレシピ文を貼り付けてください。
              「材料」「作り方」の見出しがあれば自動で整えます。<b>複数のレシピもまとめて登録できます</b>（「レシピ名：」で区切る）。
            </p>
            <textarea className="input" rows={12} placeholder={TEMPLATE} value={text} onChange={(e) => setText(e.target.value)} />
            <div className="row">
              <button type="button" className="link small" onClick={() => setText(TEMPLATE)}>書き方の例を入れる</button>
              {ai && (
                <label className="check small">
                  <input type="checkbox" checked={useAi} onChange={(e) => setUseAi(e.target.checked)} />
                  AIで整形する（書き方がバラバラな時に。有料）
                </label>
              )}
            </div>
          </>
        )}

        {error && <div className="error">{error}</div>}
        {req && error && (
          <button className="btn primary wide" onClick={manualFromRequest}>このまま手入力でレシピにする（URLは参考として保存）</button>
        )}
        {!req && error && tab === "url" && url.trim() && (
          <button className="btn wide" onClick={() => {
            setDraft({ title: "", servings: "", ingredients: [], steps: [], sourceUrl: findUrl(url) || url.trim(), sourceImages: [] });
            nav("/new");
          }}>このURLを参考にして手入力で作る</button>
        )}
        {busy && progress && <p className="hint center">{progress}</p>}
        <button className="btn primary wide" disabled={!canRun || busy || ((tab === "image" || tab === "video") && ai === false)} onClick={run}>
          {busy ? "読み取り中…" : tab === "text" && !useAi ? "整えて取り込む" : "読み取る"}
        </button>
        {tab === "image" && images.length > 0 && (
          <button className="btn wide" onClick={manualWithImages}>画像を添付して手入力する</button>
        )}
      </section>

      <div className="center">
        <Link to="/new" className="link">手入力で新しく作る</Link>
      </div>
      <p className="hint small">
        ヒント：Androidではホーム画面に追加すると、Instagramなどの「共有」からこのアプリへ直接送れます。
        iPhone・iPadでは「ショートカット」アプリで「あじめもに追加」を作ると、共有メニューから送れます（設定画面に作り方があります）。
      </p>
    </div>
  );
}
