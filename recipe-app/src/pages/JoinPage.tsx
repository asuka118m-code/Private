import { ChevronLeft } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { getJoinInfo, joinWithInvite } from "../lib/invites";
import { useSyncState } from "../lib/useSync";

/** /join/:code — 招待リンクを開いた人が、自分でアカウントを作る */
export function JoinPage() {
  const { code = "" } = useParams();
  const nav = useNavigate();
  const sync = useSyncState();
  const [info, setInfo] = useState<{ inviter: string } | null | undefined>(undefined);
  const [err, setErr] = useState("");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => { getJoinInfo(code).then(setInfo).catch((e) => { setErr(e.message); setInfo(null); }); }, [code]);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true); setErr("");
    try { await joinWithInvite(code, { name, email, password }); nav("/?joined=1", { replace: true }); }
    catch (e) { setErr((e as Error).message); }
    finally { setBusy(false); }
  }

  return (
    <div className="page">
      <header className="topbar"><Link to="/" className="back"><ChevronLeft />あじめも</Link><h1>あじめもへの招待</h1></header>
      <section className="panel welcome">
        {info === undefined ? <p className="hint">確認中…</p> : !info ? (
          <>
            <p>{err || "この招待リンクは使えません。"}</p>
            <p className="hint small">招待してくれた人に、新しいリンクを送ってもらってください。アカウントを持っている人は<Link to="/settings" className="link">ログイン</Link>してください。</p>
          </>
        ) : sync.session ? (
          <>
            <p>すでに {sync.session.user.email} でログインしています。</p>
            <p className="hint small">別の人のアカウントを作る場合は、設定からログアウトしてから、もう一度このリンクを開いてください。</p>
            <Link to="/" className="btn primary">あじめもを開く</Link>
          </>
        ) : (
          <form onSubmit={submit}>
            <h2>{info.inviter ? `${info.inviter}さんから` : ""}あじめもに招待されています</h2>
            <p className="hint">名前・メールアドレス・パスワードを決めて「アカウントを作る」を押すと、すぐに使えます。{info.inviter && `${info.inviter}さんとは自動で友だちになります。`}</p>
            <label className="field">名前（コメントなどで相手に表示されます）
              <input className="input" maxLength={40} value={name} onChange={(e) => setName(e.target.value)} placeholder="例：はなこ" autoComplete="nickname" />
            </label>
            <label className="field">メールアドレス（ログインに使います）
              <input className="input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" inputMode="email" />
            </label>
            <label className="field">パスワード（6文字以上）
              <input className="input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="new-password" />
            </label>
            <button className="btn primary wide" disabled={busy || !name.trim() || !email.trim() || password.length < 6}>{busy ? "作成中…" : "アカウントを作る"}</button>
            {err && <div className="error">{err}</div>}
          </form>
        )}
      </section>
    </div>
  );
}
