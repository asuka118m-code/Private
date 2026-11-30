// SNS投稿の「全文」キャプションを取る（リンクのプレビュー用の説明文は途中で切れていることがあるため）
import * as cheerio from "cheerio";

const UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1";
const get = (url, accept = "text/html") =>
  fetch(url, { headers: { "user-agent": UA, "accept-language": "ja,en;q=0.8", accept }, signal: AbortSignal.timeout(10000) });

/** Instagram の埋め込み表示（ログイン不要）のHTMLからキャプションを取り出す */
export function instagramEmbedCaption(html) {
  const $ = cheerio.load(html);
  const cap = $(".Caption").first();
  if (!cap.length) return captionFromJson(html);
  cap.find(".CaptionUsername, .CaptionComments").remove();
  cap.find("br").replaceWith("\n");
  return cap.text().replace(/\r/g, "").replace(/[ \t]+\n/g, "\n").trim();
}

/** ページに埋め込まれたデータ（"edge_media_to_caption" や "caption":{"text":…}）からキャプションを探す */
export function captionFromJson(html) {
  let s = String(html);
  // データが文字列の中にさらに入っている（\" になっている）ときは一段ほどく
  for (let i = 0; i < 2 && !/"edge_media_to_caption"|"caption":\{/.test(s) && /\\"(edge_media_to_caption|caption)\\"/.test(s); i++) {
    s = s.replace(/\\(["\\\/])/g, "$1");
  }
  const m = s.match(/"edge_media_to_caption"\s*:\s*\{\s*"edges"\s*:\s*\[\s*\{\s*"node"\s*:\s*\{[^{}]*?"text"\s*:\s*"((?:[^"\\]|\\.)*)"/)
    || s.match(/"caption"\s*:\s*\{[^{}]*?"text"\s*:\s*"((?:[^"\\]|\\.)*)"/);
  if (!m) return "";
  try { return JSON.parse(`"${m[1]}"`).trim(); } catch { return ""; }
}

/** YouTube のページに入っている概要欄の全文 */
export function youtubeDescription(html) {
  const m = String(html).match(/"shortDescription":"((?:[^"\\]|\\.)*)"/);
  if (!m) return "";
  try { return JSON.parse(`"${m[1]}"`).trim(); } catch { return ""; }
}

/** 投稿のURLから全文キャプションを探す。取れなければ "" */
export async function fetchFullCaption(target, html) {
  const host = target.hostname.replace(/^www\./, "");
  try {
    if (/(^|\.)instagram\.com$/i.test(host)) {
      const code = target.pathname.match(/\/(?:p|reels?|tv)\/([\w-]+)/)?.[1];
      if (!code) return "";
      const found = [captionFromJson(html || "")];
      const r = await get(`https://www.instagram.com/p/${code}/embed/captioned/`).catch(() => null);
      if (r?.ok) found.push(instagramEmbedCaption(await r.text()));
      if (!found.some(Boolean)) {
        // リール（/reel/…）のURLだとログイン画面になることがあるので、投稿（/p/…）のURLでプレビュー情報を取り直す
        const r2 = await fetch(`https://www.instagram.com/p/${code}/`, {
          headers: { "user-agent": "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)", "accept-language": "ja,en;q=0.8" },
          signal: AbortSignal.timeout(10000),
        }).catch(() => null);
        if (r2?.ok) {
          const $ = cheerio.load(await r2.text());
          found.push($('meta[property="og:description"]').attr("content") || "");
        }
      }
      return found.sort((a, b) => b.length - a.length)[0] || "";
    }
    if (/(^|\.)tiktok\.com$/i.test(host)) {
      const r = await get(`https://www.tiktok.com/oembed?url=${encodeURIComponent(target.href)}`, "application/json");
      if (!r.ok) return "";
      const j = await r.json();
      return String(j.title || "").trim();
    }
    if (/(^|\.)(youtube\.com|youtu\.be)$/i.test(host) && html) return youtubeDescription(html);
  } catch { /* 取れなければプレビューの説明文を使う */ }
  return "";
}

/** SNSのページの題名（「○○ on Instagram: …」など）から投稿者名の部分を外す */
export function snsTitle(title) {
  let s = String(title || "").trim();
  if (/instagram|threads|facebook/i.test(s)) {
    const m = s.match(/[:：]\s*["“「](.*?)["”」]?\s*$/);
    return m ? m[1] : "";
  }
  return s.replace(/\s*[|｜-]\s*(TikTok|YouTube)\s*$/i, "").replace(/\s*\|\s*.*?\(@[\w.]+\).*$/, "").trim();
}
