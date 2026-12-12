-- あじめも：アカウント招待リンク（8回目の設定）
-- リンクを開いた人が、自分で名前・メール・パスワードを入れてアカウントを作れる。
-- 1つのリンクで作れるのは1人だけ・7日で期限切れ。読み書きはサーバー（Vercel）だけが行う。
create table if not exists public.account_invites (
  code text primary key,
  created_by uuid not null references auth.users on delete cascade,
  created_at timestamptz not null default now(),
  revoked boolean not null default false,
  used_by uuid references auth.users on delete set null,
  used_at timestamptz,
  used_name text
);
alter table public.account_invites enable row level security;
-- アプリからは直接読めない（ポリシーなし）。サーバーの秘密の鍵でだけ読み書きする
