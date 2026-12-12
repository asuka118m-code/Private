// アカウント招待リンク：リンクを開いた人が自分でアカウントを作れる（Supabaseの管理画面は不要）
// 必要なもの：Vercel の SUPABASE_SERVICE_ROLE_KEY（Supabaseの秘密の鍵）と、supabase/008_account_invites.sql
import { randomBytes } from "node:crypto";
import { createClient } from "@supabase/supabase-js";

const DAYS = 7;
const notReady = "招待の準備ができていません（Vercelに SUPABASE_SERVICE_ROLE_KEY を設定し、Supabaseで 008_account_invites.sql を実行してください）";

export function makeAdmin(url, key) {
  return url && key ? createClient(url, key, { auth: { persistSession: false, autoRefreshToken: false } }) : null;
}

const expired = (row) => Date.now() - new Date(row.created_at).getTime() > DAYS * 86400_000;
const usable = (row) => row && !row.revoked && !row.used_by && !expired(row);
const tableMissing = (e) => /account_invites|schema cache|does not exist/i.test(e?.message || "");

/**
 * @param app express
 * @param opts.admin service role のクライアント（なければ null）
 * @param opts.userFrom (req) => ログイン中のユーザー
 * @param opts.canInvite (user) => 招待を作れる人か
 */
export function inviteRoutes(app, { admin, userFrom, canInvite }) {
  async function inviter(req, res) {
    const user = await userFrom(req);
    if (!user) { res.status(401).json({ error: "ログインしてください" }); return null; }
    if (!canInvite(user)) { res.status(403).json({ error: "このアカウントでは招待できません" }); return null; }
    if (!admin) { res.status(503).json({ error: notReady }); return null; }
    return user;
  }
  const fail = (res, e, fallback) => res.status(tableMissing(e) ? 503 : 500).json({ error: tableMissing(e) ? notReady : `${fallback}：${e.message}` });

  // 招待リンクを作る
  app.post("/api/invites", async (req, res) => {
    const user = await inviter(req, res);
    if (!user) return;
    const code = randomBytes(12).toString("base64url");
    const { error } = await admin.from("account_invites").insert({ code, created_by: user.id });
    if (error) return fail(res, error, "招待リンクを作れませんでした");
    res.json({ code, days: DAYS });
  });

  // 自分が作った招待（未使用で期限内のもの・最近使われたもの）
  app.get("/api/invites", async (req, res) => {
    const user = await inviter(req, res);
    if (!user) return;
    const { data, error } = await admin.from("account_invites").select("*").eq("created_by", user.id).eq("revoked", false)
      .order("created_at", { ascending: false }).limit(30);
    if (error) return fail(res, error, "招待を読み込めませんでした");
    res.json({
      invites: data.filter((r) => r.used_by || !expired(r)).map((r) => ({
        code: r.code, createdAt: new Date(r.created_at).getTime(),
        expiresAt: new Date(r.created_at).getTime() + DAYS * 86400_000,
        usedName: r.used_by ? r.used_name || "（名前なし）" : null,
      })),
    });
  });

  // 招待を取り消す（まだ使われていないもの）
  app.delete("/api/invites/:code", async (req, res) => {
    const user = await inviter(req, res);
    if (!user) return;
    const { error } = await admin.from("account_invites").update({ revoked: true }).eq("code", req.params.code).eq("created_by", user.id).is("used_by", null);
    if (error) return fail(res, error, "取り消せませんでした");
    res.json({ ok: true });
  });

  // 招待リンクを開いた人：だれからの招待か
  app.get("/api/join/:code", async (req, res) => {
    if (!admin) return res.status(503).json({ error: notReady });
    const { data, error } = await admin.from("account_invites").select("*").eq("code", req.params.code).maybeSingle();
    if (error) return fail(res, error, "招待を確認できませんでした");
    if (!usable(data)) return res.status(404).json({ error: data?.used_by ? "この招待リンクはもう使われています" : "この招待リンクは使えません（期限切れか、取り消されています）" });
    const { data: p } = await admin.from("profiles").select("name").eq("user_id", data.created_by).maybeSingle();
    res.json({ inviter: p?.name || "", days: DAYS });
  });

  // アカウントを作る
  app.post("/api/join/:code", async (req, res) => {
    if (!admin) return res.status(503).json({ error: notReady });
    const name = String(req.body?.name ?? "").trim().slice(0, 40);
    const email = String(req.body?.email ?? "").trim().toLowerCase();
    const password = String(req.body?.password ?? "");
    if (!name) return res.status(400).json({ error: "名前を入れてください" });
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return res.status(400).json({ error: "メールアドレスが正しくありません" });
    if (password.length < 6) return res.status(400).json({ error: "パスワードは6文字以上にしてください" });

    const { data: inv, error } = await admin.from("account_invites").select("*").eq("code", req.params.code).maybeSingle();
    if (error) return fail(res, error, "招待を確認できませんでした");
    if (!usable(inv)) return res.status(404).json({ error: "この招待リンクは使えません（使用済み・期限切れ・取り消し）" });

    const { data: created, error: ce } = await admin.auth.admin.createUser({ email, password, email_confirm: true, user_metadata: { name } });
    if (ce || !created?.user) {
      const m = ce?.message || "";
      return res.status(/already|registered|exists/i.test(m) ? 409 : 400).json({
        error: /already|registered|exists/i.test(m) ? "このメールアドレスはもう登録されています。ログインしてください"
          : /password/i.test(m) ? "このパスワードは使えません。別のパスワードにしてください"
          : `アカウントを作れませんでした：${m}`,
      });
    }
    const uid = created.user.id;
    // 使用済みにする（同時に2人が使った場合は、後の人のアカウントを消す）
    const { data: claimed } = await admin.from("account_invites").update({ used_by: uid, used_at: new Date().toISOString(), used_name: name })
      .eq("code", inv.code).is("used_by", null).eq("revoked", false).select("code");
    if (!claimed?.length) {
      await admin.auth.admin.deleteUser(uid);
      return res.status(404).json({ error: "この招待リンクはもう使われています" });
    }
    await admin.from("profiles").upsert({ user_id: uid, name, updated_at: new Date().toISOString() });
    // 招待した人と自動で友だちに（友だち機能の設定前なら何もしない）
    const [a, b] = uid < inv.created_by ? [uid, inv.created_by] : [inv.created_by, uid];
    await admin.from("friendships").upsert({ user_a: a, user_b: b }, { ignoreDuplicates: true });
    res.json({ ok: true });
  });
}
