// アカウント招待リンク（リンクを開いた人が自分でアカウントを作る）
import { authHeader, supabase } from "./supabase";

export interface AccountInvite { code: string; createdAt: number; expiresAt: number; usedName: string | null }

export const joinUrl = (code: string) => `${location.origin}/join/${code}`;

async function call<T>(method: string, path: string, body?: unknown): Promise<T> {
  const r = await fetch(path, {
    method,
    headers: { ...(body ? { "content-type": "application/json" } : {}), ...(await authHeader()) },
    body: body ? JSON.stringify(body) : undefined,
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || `エラー (${r.status})`);
  return j as T;
}

/** 自分が招待を作れるか */
export async function canInvite(): Promise<boolean> {
  try { return !!(await call<{ invite?: boolean }>("GET", "/api/status")).invite; } catch { return false; }
}
export const createInvite = () => call<{ code: string; days: number }>("POST", "/api/invites");
export const listInvites = async () => (await call<{ invites: AccountInvite[] }>("GET", "/api/invites")).invites;
export const revokeInvite = (code: string) => call("DELETE", `/api/invites/${encodeURIComponent(code)}`);

export const getJoinInfo = (code: string) => call<{ inviter: string; days: number }>("GET", `/api/join/${encodeURIComponent(code)}`);

/** アカウントを作って、そのままログインする */
export async function joinWithInvite(code: string, v: { name: string; email: string; password: string }) {
  await call("POST", `/api/join/${encodeURIComponent(code)}`, v);
  if (!supabase) return;
  const { error } = await supabase.auth.signInWithPassword({ email: v.email.trim(), password: v.password });
  if (error) throw new Error("アカウントはできました。設定画面からログインしてください");
}
