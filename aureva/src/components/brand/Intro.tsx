import { LETTERS, WORDMARK_WIDTH } from "./marks";

/**
 * Opening sequence. Server-rendered and animated in CSS so it starts with the first paint
 * and lifts on schedule even if JavaScript is slow. Plays once per session (see the head script).
 */
export function Intro() {
  return (
    <div className="intro fixed inset-0 z-[200] grid place-items-center bg-ink text-ivory" aria-hidden="true">
      <div className="intro__inner relative w-[min(66vw,46rem)] overflow-hidden">
        <svg viewBox={`0 0 ${WORDMARK_WIDTH} 101.5`} className="block w-full fill-current">
          <defs>
            <clipPath id="intro-word">
              {LETTERS.map((l, i) => (
                <path key={i} d={l.d} transform={`translate(${l.x} 0)`} clipRule="evenodd" />
              ))}
            </clipPath>
            <linearGradient id="intro-gold" x1="0" x2="1">
              <stop offset="0" stopColor="#c5a880" stopOpacity="0" />
              <stop offset="0.5" stopColor="#c5a880" />
              <stop offset="1" stopColor="#c5a880" stopOpacity="0" />
            </linearGradient>
          </defs>
          {LETTERS.map((l, i) => (
            <svg key={i} x={l.x} width={l.w} height="101.5" viewBox={`0 0 ${l.w} 101.5`}>
              <path d={l.d} fillRule="evenodd" className="intro__letter" style={{ animationDelay: `${0.08 + i * 0.075}s`, transformBox: "view-box" }} />
            </svg>
          ))}
          <g clipPath="url(#intro-word)">
            <rect className="intro__sweep" width={WORDMARK_WIDTH * 0.3} height="101.5" fill="url(#intro-gold)" style={{ transformBox: "fill-box" }} />
          </g>
        </svg>
      </div>
    </div>
  );
}
