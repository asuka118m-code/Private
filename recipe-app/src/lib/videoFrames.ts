// 動画から一定間隔で画面を切り出す（端末の中だけで処理。動画そのものはどこにも送らない）

export interface FrameOptions {
  maxFrames?: number; // 切り出す最大枚数
  longSide?: number; // 画像の長い辺（px）
  onProgress?: (done: number, total: number) => void;
}

const once = (el: HTMLMediaElement, ev: string) =>
  new Promise<void>((resolve, reject) => {
    const ok = () => { cleanup(); resolve(); };
    const ng = () => { cleanup(); reject(new Error("動画を読み込めませんでした（この形式には対応していないかもしれません）")); };
    const cleanup = () => { el.removeEventListener(ev, ok); el.removeEventListener("error", ng); };
    el.addEventListener(ev, ok, { once: true });
    el.addEventListener("error", ng, { once: true });
  });

/** 小さな白黒の画像にして、前の画面とほとんど同じかどうか比べるための値 */
function signature(ctx: CanvasRenderingContext2D, w: number, h: number): number[] {
  const s = document.createElement("canvas");
  s.width = 48; s.height = 48;
  const c = s.getContext("2d")!;
  c.drawImage(ctx.canvas, 0, 0, w, h, 0, 0, 48, 48);
  const d = c.getImageData(0, 0, 48, 48).data;
  const out: number[] = [];
  for (let i = 0; i < d.length; i += 4) out.push((d[i] + d[i + 1] + d[i + 2]) / 3);
  return out;
}
// 変わったマスの割合（テロップの文字が変わっただけでも拾えるように、マスごとに見る）
const diff = (a: number[], b: number[]) => a.filter((v, i) => Math.abs(v - b[i]) > 18).length / a.length;

/** 動画ファイルから画面を切り出して JPEG の Blob で返す。ほぼ同じ画面は1枚にまとめる */
export async function extractFrames(file: Blob, { maxFrames = 24, longSide = 768, onProgress }: FrameOptions = {}): Promise<Blob[]> {
  const url = URL.createObjectURL(file);
  const v = document.createElement("video");
  v.muted = true;
  v.playsInline = true;
  v.preload = "auto";
  v.src = url;
  try {
    await once(v, "loadeddata");
    // iPhone では一度再生しないと画面を取り出せないことがある
    try { await v.play(); v.pause(); } catch { /* 再生できなくても続ける */ }
    const duration = Number.isFinite(v.duration) ? v.duration : 0;
    if (!duration) throw new Error("動画の長さがわかりませんでした");
    const step = Math.max(1.5, duration / maxFrames);
    const times: number[] = [];
    for (let t = Math.min(0.5, duration / 2); t < duration; t += step) times.push(t);
    if (duration - times[times.length - 1] > 1) times.push(Math.max(0, duration - 0.3)); // 最後（完成した料理が映ることが多い）

    const scale = Math.min(1, longSide / Math.max(v.videoWidth, v.videoHeight));
    const w = Math.round(v.videoWidth * scale), h = Math.round(v.videoHeight * scale);
    const canvas = document.createElement("canvas");
    canvas.width = w; canvas.height = h;
    const ctx = canvas.getContext("2d", { willReadFrequently: true })!;

    const frames: Blob[] = [];
    let last: number[] | null = null;
    for (const [i, t] of times.entries()) {
      v.currentTime = t;
      await once(v, "seeked");
      ctx.drawImage(v, 0, 0, w, h);
      const sig = signature(ctx, w, h);
      onProgress?.(i + 1, times.length);
      if (last && diff(sig, last) === 0) continue; // まったく同じ画面（止まっている場面）
      last = sig;
      const b = await new Promise<Blob | null>((r) => canvas.toBlob(r, "image/jpeg", 0.72));
      if (b) frames.push(b);
    }
    if (!frames.length) throw new Error("動画から画面を取り出せませんでした");
    return frames;
  } finally {
    v.removeAttribute("src");
    v.load();
    URL.revokeObjectURL(url);
  }
}
