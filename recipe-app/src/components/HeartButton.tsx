import { useState } from "react";
import { haptic } from "../lib/haptics";

/** お気に入りのハート。押すとぽんっと弾けて、小さなハートが飛び散る */
export function HeartButton({ on, onToggle, className = "" }: { on: boolean; onToggle: () => void; className?: string }) {
  const [burst, setBurst] = useState(0);
  return (
    <button
      type="button"
      className={`heart ${on ? "on" : ""} ${className}`}
      aria-pressed={on}
      aria-label={on ? "お気に入りから外す" : "お気に入りにする"}
      data-haptic="off"
      onClick={(e) => {
        e.preventDefault();
        e.stopPropagation();
        if (!on) { setBurst((b) => b + 1); haptic("success"); } else haptic();
        onToggle();
      }}
    >
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
      </svg>
      {on && burst > 0 && (
        <span key={burst} className="heart-burst" aria-hidden="true">
          <span className="heart-ring" />
          {Array.from({ length: 7 }, (_, i) => (
            <i key={i} style={{ ["--a" as string]: `${i * (360 / 7) + 10}deg`, ["--d" as string]: `${20 + (i % 3) * 6}px` }}>♥</i>
          ))}
        </span>
      )}
    </button>
  );
}
