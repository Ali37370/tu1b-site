"use client";
import { useLang } from "./providers";

/** Two endless bands of TU1B words crossing each other — streamer-overlay energy between sections. */
export function Marquee() {
  const { t } = useLang();
  const words = [...t.marquee];
  const row = (key: string) =>
    Array.from({ length: 4 }).flatMap((_, k) =>
      words.map((w, i) => (
        <span key={`${key}${k}-${i}`} className="marquee-item">
          {w}
          <svg viewBox="0 0 24 24" className="marquee-star" aria-hidden>
            <path d="M12 2l2.4 7.4H22l-6.2 4.5 2.4 7.4L12 16.8 5.8 21.3l2.4-7.4L2 9.4h7.6z" fill="currentColor" />
          </svg>
        </span>
      ))
    );
  return (
    <div className="marquee-wrap" aria-hidden dir="ltr">
      <div className="marquee marquee-a">
        <div className="marquee-track">{row("a")}</div>
      </div>
      <div className="marquee marquee-b">
        <div className="marquee-track marquee-rev">{row("b")}</div>
      </div>
    </div>
  );
}
