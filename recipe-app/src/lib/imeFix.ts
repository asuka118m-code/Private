// iPhoneの日本語入力（「あ」を続けて押して「い」「う」と切り替えるトグル入力など）が、
// 1文字ごとに確定されてしまう問題への対策。
// React は文字を打つたびに入力欄の「初期値（value属性）」も書き換えるが、Safari は変換中にこれが変わると
// 変換中の文字を確定してしまう。初期値は画面の表示には使われないので、入力中の欄では書き換えないようにする。

export function installImeFix() {
  for (const proto of [HTMLInputElement.prototype, HTMLTextAreaElement.prototype]) {
    const d = Object.getOwnPropertyDescriptor(proto, "defaultValue");
    if (!d?.set || !d.get) continue;
    Object.defineProperty(proto, "defaultValue", {
      configurable: true,
      enumerable: d.enumerable,
      get() { return d.get!.call(this); },
      set(v: string) {
        if (document.activeElement === this) return; // 入力中の欄はそのまま
        d.set!.call(this, v);
      },
    });
  }
  const setAttr = Element.prototype.setAttribute;
  Element.prototype.setAttribute = function (name: string, value: string) {
    if (name === "value" && this instanceof HTMLInputElement && document.activeElement === this) return;
    return setAttr.call(this, name, value);
  };
}
