// 押した時の「ブルッ」という手ごたえ（振動）。
// iPhone（Safari 18以降）は振動の命令が無いので、スイッチ型のチェックボックスを押した時の手ごたえを借りる。
// Android は navigator.vibrate を使う。

let label: HTMLLabelElement | null = null;

function iosSwitch(): HTMLLabelElement {
  if (label) return label;
  const input = document.createElement("input");
  input.type = "checkbox";
  input.setAttribute("switch", "");
  input.id = "haptic-switch";
  input.style.display = "none";
  label = document.createElement("label");
  label.htmlFor = input.id;
  label.style.display = "none";
  label.setAttribute("aria-hidden", "true");
  document.body.append(input, label);
  return label;
}

export function haptic(kind: "light" | "success" = "light") {
  try {
    if (typeof navigator.vibrate === "function") {
      navigator.vibrate(kind === "success" ? [12, 60, 18] : 10);
      return;
    }
    if (/iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1)) {
      iosSwitch().click();
      if (kind === "success") setTimeout(() => iosSwitch().click(), 90);
    }
  } catch { /* 振動できなくても何もしない */ }
}

// 手ごたえを付けるもの（ボタン・タブ・カテゴリ・チェック・カード）
const TARGETS = "button, .btn, .chip, .fab, .card, .view-tabs > *, input[type=checkbox], label.check";

/** アプリ全体で、押した時に振動させる。チェックを入れた時は少し強め */
export function installHaptics() {
  document.addEventListener("click", (e) => {
    const t = e.target as HTMLElement | null;
    if (!t || t.closest("#haptic-switch") || t === label) return;
    const el = t.closest<HTMLElement>(TARGETS);
    if (!el || (el as HTMLButtonElement).disabled || el.dataset.haptic === "off") return;
    const checked = el instanceof HTMLInputElement && el.type === "checkbox" && el.checked;
    haptic(checked || el.classList.contains("primary") ? "success" : "light");
  }, true);
  // iPhone で :active（押している間の見た目）を効かせるため
  document.addEventListener("touchstart", () => {}, { passive: true });
}
