// Claude API による抽出（ANTHROPIC_API_KEY 等の認証情報がある場合のみ使用）
import Anthropic from "@anthropic-ai/sdk";

const RECIPE = {
  type: "object",
  properties: {
    title: { type: "string" },
    servings: { type: "string", description: "何人分など。不明なら空文字" },
    ingredients: {
      type: "array",
      items: {
        type: "object",
        properties: {
          name: { type: "string", description: "材料名のみ" },
          amount: { type: "string", description: "分量。記載がなければ空文字" },
          mark: { type: "string", description: "A・B・★などの印。無ければ空文字" },
        },
        required: ["name", "amount", "mark"],
        additionalProperties: false,
      },
    },
    steps: { type: "array", items: { type: "string" }, description: "作る順の手順。番号は付けない" },
    images: { type: "array", items: { type: "integer" }, description: "このレシピが載っている画像の番号（1から）。画像がなければ空配列" },
  },
  required: ["title", "servings", "ingredients", "steps", "images"],
  additionalProperties: false,
};

const SCHEMA = {
  type: "object",
  properties: { recipes: { type: "array", items: RECIPE } },
  required: ["recipes"],
  additionalProperties: false,
};

const SYSTEM = `あなたは料理レシピの整理係です。与えられた画像やテキストからレシピを読み取り、JSONで返します。
- 材料は1つずつ分け、分量は amount に入れる（「大さじ1」「200g」「少々」など原文どおり）。
- 調味料のまとまりを表す印（A、B、★、◎など）は mark に入れ、name には含めない。印が無ければ空文字。
- 手順は作る順に1ステップずつ。番号や「STEP」は付けない。
- 書かれていない材料や手順を創作しない。レシピが読み取れない場合は空配列にする。
- 複数のレシピが含まれていれば、それぞれ別のレシピとして recipes に入れる。
- images には、そのレシピ（料理の写真・材料・作り方）が載っている画像の番号だけを入れる。別の料理の画像は入れない。
- 外国語のレシピは、料理名・材料名・手順を自然な日本語に翻訳する。材料名は日本で一般的な呼び方にする（例：scallion→長ねぎ、all-purpose flour→薄力粉）。
- 海外の単位は、元の分量のあとに日本の単位を括弧で書き添える（例：1 cup→1カップ（240ml）、1 tbsp→大さじ1、8 oz→8オンス（約225g）、1 lb→1ポンド（約450g）、350°F→180℃）。
- 日本語で出力する。`;

const VIDEO_PROMPT = `これはレシピ動画から数秒ごとに切り出した画面です（時間順）。
画面に出ている文字（テロップ・材料の一覧・分量）と映っている作業の流れから、レシピを1つにまとめてください。
- 料理名は、画面やキャプションに出ている名前を使う。わからなければ見た目から短く付ける。
- 材料と分量は、画面やキャプションに書かれているものだけを入れる。書かれていない分量は空にする（推測で数字を作らない）。
- 作り方は、テロップと映像の流れから、短い手順に分ける。同じ内容が続く画面は1つの手順にまとめる。
- 宣伝・あいさつ・「保存してね」などは入れない。`;

let client;
export function aiAvailable() {
  return Boolean(process.env.ANTHROPIC_API_KEY || process.env.ANTHROPIC_AUTH_TOKEN);
}

/** 日本語（ひらがな・カタカナ）が含まれているか */
export const looksJapanese = (s) => /[ぁ-んァ-ヶ]/.test(String(s || ""));

export async function extractWithClaude({ text, images = [], video = false }) {
  client ??= new Anthropic();
  const content = [
    ...images.flatMap((img, i) => [
      ...(video ? [] : [{ type: "text", text: `画像${i + 1}:` }]),
      { type: "image", source: { type: "base64", media_type: img.mediaType, data: img.data } },
    ]),
    { type: "text", text: video ? VIDEO_PROMPT + (text ? `\n\n投稿のキャプション（参考）:\n${text}` : "") : text ? `以下からレシピを抽出してください。\n\n${text}` : "この画像からレシピを抽出してください。" },
  ];
  // 軽量・低価格の Claude Haiku 5.5（環境変数 CLAUDE_MODEL で変更可）
  const response = await client.messages.create({
    model: process.env.CLAUDE_MODEL || "claude-haiku-5-5",
    max_tokens: 16000,
    output_config: { effort: "low", format: { type: "json_schema", schema: SCHEMA } },
    system: SYSTEM,
    messages: [{ role: "user", content }],
  });
  if (response.stop_reason === "refusal") throw new Error("AIがこの内容の解析を断りました。テキスト貼り付けでお試しください");
  if (response.stop_reason === "max_tokens") throw new Error("レシピが長すぎて解析しきれませんでした");
  const out = response.content.find((b) => b.type === "text");
  if (!out) throw new Error("AIの応答が空でした");
  const recipes = JSON.parse(out.text).recipes ?? [];
  // 画像の番号（1から）→ 0から。範囲外や重複は捨てる。動画・テキストでは使わない
  return recipes.map(({ images: nums, ...r }) => {
    const idx = video || !images.length ? [] : [...new Set((nums ?? []).map((n) => n - 1))].filter((n) => Number.isInteger(n) && n >= 0 && n < images.length);
    return idx.length ? { ...r, imageIndexes: idx } : r;
  });
}
