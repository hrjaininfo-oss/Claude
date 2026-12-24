import React from "react";
import { AbsoluteFill } from "remotion";
import { layer, type Cam } from "../engine/camera";
import { f1, noise, rand } from "../engine/math";
import { mixLight, tint } from "../engine/light";

export type BackgroundProps = { t: number; cam: Cam; fx: { door: number; ghost: number; flash: number; ghostOut: number } };
const L = "#120f22";
const R = (n: number) => Array.from({ length: n }, (_, i) => i);
const Svg: React.FC<{ children: React.ReactNode; blur?: number }> = ({ children, blur }) => (
  <AbsoluteFill style={blur && blur > 0.4 ? { filter: `blur(${blur.toFixed(1)}px)` } : undefined}><svg viewBox="0 0 1920 1080" width={1920} height={1080}>{children}</svg></AbsoluteFill>
);

/** Pointed Mughal arch. x,y = middle of the base. */
const arch = (x: number, y: number, w: number, h: number) => {
  const a = w / 2; const s = y - h + w * 0.62;
  return `M${x - a},${y}V${s}C${x - a},${s - w * 0.3} ${x - a * 0.45},${s - w * 0.42} ${x},${y - h}C${x + a * 0.45},${s - w * 0.42} ${x + a},${s - w * 0.3} ${x + a},${s}V${y}Z`;
};
const dome = (x: number, y: number, w: number, h: number) => `M${x - w * 0.42},${y}C${x - w * 0.7},${y - h * 0.5} ${x - w * 0.2},${y - h * 0.72} ${x},${y - h}C${x + w * 0.2},${y - h * 0.72} ${x + w * 0.7},${y - h * 0.5} ${x + w * 0.42},${y}Z`;

type C = (h: string) => string;
const Chhatri: React.FC<{ x: number; y: number; w: number; c: C }> = ({ x, y, w, c }) => (
  <g stroke={c(L)} strokeWidth={4} strokeLinejoin="round">
    <rect x={x - w * 0.42} y={y - w * 0.62} width={w * 0.84} height={w * 0.62} fill={c("#1b1836")} />
    {[-0.42, -0.14, 0.14, 0.34].map((k) => <rect key={k} x={x + k * w} y={y - w * 0.62} width={w * 0.09} height={w * 0.62} fill={c(k < 0 ? "#7a6a94" : "#4d4570")} />)}
    <path d={dome(x, y - w * 0.7, w, w * 0.78)} fill={c("#54497a")} />
    <path d={dome(x - w * 0.09, y - w * 0.72, w * 0.62, w * 0.66)} fill={c("#8375a4")} stroke="none" opacity={0.75} />
    <rect x={x - w * 0.56} y={y - w * 0.74} width={w * 1.12} height={w * 0.12} rx={4} fill={c("#6a5d8c")} />
    <path d={`M${x},${y - w * 1.46}V${y - w * 1.72}`} strokeWidth={6} />
    <rect x={x - w * 0.52} y={y - 4} width={w * 1.04} height={12} fill={c("#6a5d8c")} />
  </g>
);

const Jharokha: React.FC<{ x: number; y: number; w: number; h: number; c: C; glow: string; amount: number; shutter?: boolean; children?: React.ReactNode }> = ({ x, y, w, h, c, glow, amount, shutter, children }) => {
  const id = `j${x}${y}`;
  return (
    <g stroke={c(L)} strokeWidth={4} strokeLinejoin="round">
      <path d={arch(x, y, w * 1.3, h * 1.16)} fill={c("#6c5f8e")} />
      <clipPath id={id}><path d={arch(x, y, w, h)} /></clipPath>
      <path d={arch(x, y, w, h)} fill={c("#120f26")} />
      <g clipPath={`url(#${id})`} stroke="none">
        <path d={arch(x, y, w, h)} fill={glow} opacity={amount} />
        {children}
      </g>
      {shutter && <g transform={`rotate(7 ${x - w / 2} ${y - h * 0.6})`}><path d={`M${x - w * 0.5},${y - h * 0.62}h${w * 0.36}v${h * 0.62}h${-w * 0.36}Z`} fill={c("#3c3047")} /><path d={`M${x - w * 0.5},${y - h * 0.4}h${w * 0.36}M${x - w * 0.5},${y - h * 0.2}h${w * 0.36}`} /></g>}
      <path d={arch(x, y, w, h)} fill="none" />
      <path d={`M${x - w * 0.8},${y}h${w * 1.6}l${-w * 0.12},${h * 0.13}h${-w * 1.36}Z`} fill={c("#7d6f9e")} />
      {[-0.5, -0.17, 0.17].map((k) => <path key={k} d={`M${x + k * w},${y + h * 0.13}q${w * 0.06},${h * 0.13} ${w * 0.17},${h * 0.13}t${w * 0.17},${-h * 0.13}`} fill={c("#51477180".slice(0, 7))} />)}
    </g>
  );
};

/** The spirit: long hair, veil, burning eyes. Always moving. */
export const Ghost: React.FC<{ t: number; reach?: number }> = ({ t, reach = 0 }) => {
  const w = (k: number, a: number) => f1(Math.sin(t * 2.4 + k) * a);
  return (
    <g>
      <ellipse cx={0} cy={-90} rx={95} ry={135} fill="url(#ghostGlow)" />
      <path d={`M-26,-150C-56,-110 -52,-40 ${-60 + +w(0, 8)},${w(1, 6)}Q${-42 + +w(1, 6)},-14 ${-30 + +w(2, 8)},8Q-14,-12 ${w(3, 8)},10Q14,-12 ${30 + +w(4, 8)},6Q42,-14 ${60 + +w(5, 8)},${w(6, 6)}C52,-40 56,-110 26,-150Z`} fill="#dfeaf6" opacity={0.92} />
      <path d={`M4,-140C30,-100 34,-40 ${24 + +w(4, 7)},2Q42,-14 ${60 + +w(5, 8)},${w(6, 6)}C52,-40 56,-110 26,-150Z`} fill="#8fa6cc" opacity={0.7} />
      {reach > 0.02 && [-1, 1].map((s) => <g key={s} opacity={reach}><path d={`M${s * 30},-112Q${s * 62},-112 ${s * 78},${-138 + +w(s, 6)}`} fill="none" stroke="#c4d4ea" strokeWidth={13} strokeLinecap="round" />{[-0.5, 0, 0.5].map((q) => <path key={q} d={`M${s * 78},${-138 + +w(s, 6)}l${s * (12 + q * 8)},${-16 + q * 16}`} stroke="#e8f1fa" strokeWidth={4.5} strokeLinecap="round" />)}</g>)}
      <path d={`M0,-206C-40,-206 -40,-160 -36,-120Q${-40 + +w(2, 5)},-90 ${-34 + +w(3, 6)},-70L-14,-112H14L${34 + +w(4, 6)},-70Q${40 + +w(5, 5)},-90 36,-120C40,-160 40,-206 0,-206Z`} fill="#0b0a14" />
      <path d="M0,-190C-20,-190 -23,-166 -20,-148C-16,-130 -8,-122 0,-122C8,-122 16,-130 20,-148C23,-166 20,-190 0,-190Z" fill="#cfdcec" />
      {[-9, 9].map((x) => <g key={x}><ellipse cx={x} cy={-158} rx={7} ry={9} fill="#120508" /><circle cx={x} cy={-158} r={f1(3.4 + Math.sin(t * 9) * 0.7)} fill="#ff4128" /><circle cx={x} cy={-158} r={11} fill="#ff4128" opacity={0.28} /></g>)}
      <ellipse cx={0} cy={-137} rx={5 + reach * 2} ry={5 + reach * 7} fill="#17060a" />
      <path d="M-16,-192Q-26,-160 -18,-126M12,-194Q26,-160 19,-128" stroke="#0b0a14" strokeWidth={7} fill="none" strokeLinecap="round" />
    </g>
  );
};

const Tree: React.FC<{ x: number; y: number; s: number; flip?: boolean; fill: string; t: number }> = ({ x, y, s, flip, fill, t }) => (
  <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s}) skewX(${f1(noise(t * 0.5, x) * 0.7)})`} fill="none" stroke={fill} strokeLinecap="round" strokeLinejoin="round">
    <path d="M-26,10C-10,-60 -14,-120 -8,-180C-4,-230 10,-250 14,-300" strokeWidth={34} />
    <path d="M-8,-170C30,-210 70,-220 96,-280M-8,-200C-50,-240 -70,-260 -84,-330M12,-280C40,-330 44,-360 78,-400M12,-290C-10,-340 -8,-380 -30,-420" strokeWidth={16} />
    <path d="M60,-232Q110,-236 146,-262M96,-280Q90,-320 112,-350M-64,-272Q-110,-280 -134,-320M-84,-330Q-76,-370 -96,-396M78,-400Q110,-410 124,-440M56,-364Q50,-400 58,-430M-22,-390Q-54,-410 -58,-446M-6,-350Q24,-370 20,-402" strokeWidth={7} />
    <path d="M130,-255L160,-240M112,-350L134,-366M-134,-320L-162,-322M-96,-396L-118,-410M-58,-446L-50,-470M124,-440L150,-442" strokeWidth={4} />
    <path d="M-30,10L-62,26M-10,10L22,28" strokeWidth={16} />
  </g>
);

export const HaveliBack: React.FC<BackgroundProps> = ({ t, cam, fx }) => {
  const f = fx.flash;
  const c: C = (h) => tint(h, mixLight([1, 1, 1], [1.7, 1.75, 1.75], f));
  const blur = Math.max(0, cam.zoom - 1.9) * 3.2;
  const lamp = 0.4 + 0.1 * noise(t * 7, 9);
  const stone = "#4a4270"; const lit = "#6b5f92"; const dark = "#332d56";
  const door = 1 - fx.door * 0.82;
  return (
    <>
      {/* sky */}
      <Svg blur={blur * 0.6}>
        <defs>
          <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={c("#0a0d26")} /><stop offset=".45" stopColor={c("#1d2150")} /><stop offset=".75" stopColor={c("#4a3a78")} /><stop offset="1" stopColor={c("#7a4f86")} /></linearGradient>
          <radialGradient id="halo"><stop offset="0" stopColor="#dfe6ff" stopOpacity=".6" /><stop offset=".3" stopColor="#aab8f0" stopOpacity=".24" /><stop offset="1" stopColor="#8d9ae0" stopOpacity="0" /></radialGradient>
          <radialGradient id="ghostGlow"><stop offset="0" stopColor="#a8ffe9" stopOpacity=".6" /><stop offset="1" stopColor="#7fe8d8" stopOpacity="0" /></radialGradient>
        </defs>
        <rect width={1920} height={1080} fill="url(#sky)" />
        <g transform={layer(cam, 0.12)}>
          {R(90).map((i) => <circle key={i} cx={rand(i) * 2100 - 90} cy={rand(i + 200) * 520} r={0.8 + rand(i + 400) * 1.6} fill="#fff" opacity={f1(0.35 + 0.5 * Math.abs(Math.sin(t * (0.6 + rand(i)) + i)))} />)}
          <circle cx={560} cy={215} r={330} fill="url(#halo)" />
          <circle cx={560} cy={215} r={92} fill="#f1f0e2" />
          <g fill="#cfcdbf" opacity={0.75}><circle cx={532} cy={190} r={17} /><circle cx={590} cy={236} r={23} /><circle cx={545} cy={255} r={10} /><circle cx={598} cy={178} r={9} /></g>
          {R(7).map((i) => {
            const x = ((rand(i + 9) * 2600 + t * (9 + i * 2)) % 2600) - 340; const y = 100 + rand(i + 30) * 330; const s = 0.8 + rand(i + 50) * 0.9;
            return <g key={i} transform={`translate(${f1(x)} ${f1(y)}) scale(${f1(s)})`} fill={c(i % 2 ? "#3a3566" : "#2b2a58")} opacity={0.62}><path d="M-190,20C-200,-6 -150,-14 -130,-8C-120,-44 -60,-48 -44,-22C-20,-58 50,-50 60,-16C90,-34 130,-20 130,2C170,-4 200,10 190,22C120,34 -120,34 -190,20Z" /></g>;
          })}
          {f > 0.05 && <g opacity={f} fill="none" stroke="#f4f7ff" strokeLinejoin="round"><path d="M1010,-20L960,90L1002,96L930,220L968,226L900,360" strokeWidth={9} /><path d="M930,220L870,268L884,300M1002,96L1050,170L1036,214" strokeWidth={4} /><path d="M1010,-20L960,90L1002,96L930,220L968,226L900,360" strokeWidth={28} opacity={0.25} /></g>}
        </g>
      </Svg>

      <Svg blur={blur * 0.8}>
        <g transform={layer(cam, 0.4)}>
          <path d="M-900,640C-500,520 -200,610 200,570C500,540 700,600 1000,560C1400,520 1700,600 2100,550C2500,510 2800,600 3000,590V1400H-900Z" fill={c("#2a2656")} />
          {[-120, 60, 330, 1720, 1880, 2080].map((x, i) => <Tree key={x} x={x} y={600} s={0.42 + rand(i) * 0.25} flip={i % 2 > 0} fill={c("#221e48")} t={t} />)}
        </g>
      </Svg>

      {/* haveli */}
      <Svg blur={blur}>
        <defs>
          <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1a1638" stopOpacity="0" /><stop offset="1" stopColor="#1a1638" stopOpacity=".62" /></linearGradient>
          <radialGradient id="spill"><stop offset="0" stopColor="#9dffe2" stopOpacity=".55" /><stop offset="1" stopColor="#7be3cf" stopOpacity="0" /></radialGradient>
        </defs>
        <g transform={layer(cam, 0.75)}>
          <g stroke={c(L)} strokeWidth={5} strokeLinejoin="round">
            <Chhatri x={1280} y={262} w={126} c={c} />
            <rect x={1130} y={262} width={300} height={134} fill={c(stone)} />
            <rect x={1133} y={264} width={56} height={130} fill={c(lit)} stroke="none" />
            <rect x={1116} y={258} width={328} height={14} fill={c("#7d6f9e")} />
            {[1166, 1223, 1280, 1337, 1394].map((x) => <path key={x} d={arch(x, 338, 32, 50)} fill={c("#1b1836")} />)}
            <rect x={960} y={360} width={640} height={620} fill={c(stone)} />
            <rect x={963} y={363} width={110} height={600} fill={c(lit)} stroke="none" opacity={0.75} />
            <path d="M1600,360V980H1690V400Z" fill={c(dark)} />
            {/* parapet with broken teeth */}
            {R(17).map((i) => [4, 11].includes(i) ? <path key={i} d={`M${958 + i * 38},362v-10l12,-6l16,14v2Z`} fill={c(lit)} /> : <path key={i} d={`M${958 + i * 38},362v-24q15,-20 30,0v24Z`} fill={c(lit)} />)}
            <rect x={940} y={360} width={690} height={18} fill={c("#7d6f9e")} />
            <rect x={948} y={556} width={668} height={16} fill={c("#7d6f9e")} />
          </g>
          {/* towers */}
          {[[930, lit], [1640, stone]].map(([x, col], i) => (
            <g key={i} stroke={c(L)} strokeWidth={5} strokeLinejoin="round">
              <Chhatri x={x as number} y={300} w={120} c={c} />
              <path d={`M${(x as number) - 66},300h132l10,680h-152Z`} fill={c(col as string)} />
              <path d={`M${(x as number) + 24},303h40l9,660h-49Z`} fill={c(i ? dark : stone)} stroke="none" />
              <rect x={(x as number) - 78} y={296} width={156} height={16} fill={c("#7d6f9e")} />
              <Jharokha x={x as number} y={446} w={44} h={86} c={c} glow="#ffb45e" amount={i ? 0 : lamp} />
              <Jharokha x={x as number} y={640} w={44} h={86} c={c} glow="#ffb45e" amount={0} shutter={i > 0} />
            </g>
          ))}
          <Jharokha x={1070} y={510} w={58} h={100} c={c} glow="#ffb45e" amount={0} shutter />
          <Jharokha x={1490} y={510} w={58} h={100} c={c} glow="#ffb45e" amount={lamp * 0.8} />
          <Jharokha x={1078} y={694} w={54} h={92} c={c} glow="#ffb45e" amount={0} />
          <Jharokha x={1482} y={694} w={54} h={92} c={c} glow="#ffb45e" amount={0} shutter />
          {/* the window where the ghost appears */}
          <Jharokha x={1280} y={534} w={104} h={158} c={c} glow="#6fe0cb" amount={fx.ghost * 0.55}>
            <g transform={`translate(${f1(1280 + Math.sin(t * 1.3) * 5)} ${f1(562 + (1 - fx.ghost) * 34)}) scale(.74)`} opacity={fx.ghost}><Ghost t={t} /></g>
          </Jharokha>
          {/* cracks, missing plaster, creepers */}
          <g fill="none" stroke={c("#241f42")} strokeWidth={3.5} strokeLinecap="round" strokeLinejoin="round">
            <path d="M1180,380l-14,38l18,26l-10,34M1420,574l16,34l-12,24l20,36M1000,590l14,30l-8,24M1560,420l-16,26l10,30" />
            <g fill={c("#5c3f4c")} strokeWidth={2.5}><path d="M1372,398h30v12h22v13h-46v-12h-14Z" /><path d="M1150,640h26v12h18v12h-50v-12h6Z" /></g>
          </g>
          <g fill="none" stroke={c("#1f3a3c")} strokeWidth={7} strokeLinecap="round">
            <path d="M1606,960C1580,860 1626,760 1590,660C1570,590 1612,500 1590,420M1590,660Q1550,640 1536,600M1600,800Q1566,790 1550,750" />
            {R(26).map((i) => <circle key={i} cx={1592 + Math.sin(i * 1.7) * 22} cy={410 + i * 20} r={5 + rand(i) * 6} fill={c("#29504a")} stroke="none" />)}
          </g>
          {/* door */}
          <g stroke={c(L)} strokeWidth={5} strokeLinejoin="round">
            <path d={arch(1280, 800, 226, 252)} fill={c("#7d6f9e")} />
            <path d={arch(1280, 800, 190, 226)} fill={c("#5a4f80")} />
            <clipPath id="doorway"><path d={arch(1280, 800, 150, 200)} /></clipPath>
            <path d={arch(1280, 800, 150, 200)} fill="#07060f" />
            <g clipPath="url(#doorway)">
              <ellipse cx={1280} cy={730} rx={120} ry={150} fill="url(#spill)" opacity={fx.door} />
              <g transform={`translate(1205 0) scale(${door.toFixed(3)} 1) translate(-1205 0)`}><path d="M1205,580h75v220h-75Z" fill={c("#5a3b34")} />{[1222, 1240, 1258].map((x) => <path key={x} d={`M${x},590V800`} strokeWidth={3} />)}{[650, 700, 750].map((y) => <g key={y} fill={c("#a98a4e")} strokeWidth={2}><circle cx={1231} cy={y} r={4} /><circle cx={1249} cy={y} r={4} /><circle cx={1267} cy={y} r={4} /></g>)}</g>
              <g transform={`translate(1355 0) scale(${door.toFixed(3)} 1) translate(-1355 0)`}><path d="M1280,580h75v220h-75Z" fill={c("#48302c")} />{[1298, 1316, 1336].map((x) => <path key={x} d={`M${x},590V800`} strokeWidth={3} />)}{[650, 700, 750].map((y) => <g key={y} fill={c("#a98a4e")} strokeWidth={2}><circle cx={1291} cy={y} r={4} /><circle cx={1309} cy={y} r={4} /><circle cx={1327} cy={y} r={4} /></g>)}<circle cx={1294} cy={722} r={9} fill="none" strokeWidth={5} stroke={c("#c8a45c")} /></g>
            </g>
          </g>
          <rect x={860} y={300} width={860} height={680} fill="url(#fade)" />
          <ellipse cx={1280} cy={800} rx={210} ry={90} fill="url(#spill)" opacity={fx.door * 0.8} />
        </g>
      </Svg>
    </>
  );
};

export const HaveliGround: React.FC<BackgroundProps> = ({ t, cam, fx }) => {
  const c: C = (h) => tint(h, mixLight([1, 1, 1], [1.7, 1.75, 1.75], fx.flash));
  const out = Math.min(1, fx.ghostOut);
  const rush = Math.max(0, fx.ghostOut - 1) ** 2.2; // the final lunge at the camera
  return (
    <g transform={layer(cam, 1)}>
      <defs><linearGradient id="soil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={c("#3c3a66")} /><stop offset=".45" stopColor={c("#2a2a50")} /><stop offset="1" stopColor={c("#171732")} /></linearGradient></defs>
      <path d="M-1400,770C-700,740 -200,752 300,756C800,760 1100,742 1500,750C2000,758 2600,738 3400,770V1700H-1400Z" fill="url(#soil)" />
      <path d="M1310,752C1300,790 1180,812 900,832C500,858 -300,850 -1400,842V930C-300,952 700,956 1160,908C1420,876 1476,800 1466,752Z" fill={c("#5d5078")} />
      <path d="M1310,752C1300,790 1180,812 900,832C500,858 -300,850 -1400,842V850C-300,862 520,868 920,842C1200,822 1322,794 1332,752Z" fill={c("#7c6d96")} opacity={0.6} />
      {R(46).map((i) => <ellipse key={i} cx={-500 + rand(i) * 1750} cy={856 + rand(i + 70) * 66} rx={7 + rand(i + 9) * 16} ry={3 + rand(i + 5) * 4} fill={c(i % 3 ? "#4a4066" : "#85769f")} />)}
      {/* old iron fence */}
      <g stroke={c("#1a1732")} strokeWidth={6} strokeLinecap="round" fill="none">
        <path d="M-1400,712H760M-1400,752H760" />
        {R(62).map((i) => <path key={i} d={`M${-1390 + i * 35},774V${692 + rand(i) * 8}l0,-8`} strokeWidth={i % 6 ? 5 : 11} />)}
      </g>
      {R(150).map((i) => {
        const x = -900 + rand(i + 1) * 3300; const front = i % 3 === 0; const y = front ? 960 + rand(i + 3) * 130 : 772 + rand(i + 3) * 42;
        if (!front && x > 1270 && x < 1500) return null;
        const b = noise(t * 1.4 + x * 0.004, 3) * 9;
        return <path key={i} d={`M${f1(x - 10)},${f1(y)}Q${f1(x - 12)},${f1(y - 18)} ${f1(x - 18 + b)},${f1(y - 30)}Q${f1(x - 6)},${f1(y - 18)} ${f1(x - 3)},${f1(y - 8)}Q${f1(x)},${f1(y - 28)} ${f1(x + 3 + b)},${f1(y - 46)}Q${f1(x + 5)},${f1(y - 20)} ${f1(x + 5)},${f1(y - 8)}Q${f1(x + 10)},${f1(y - 24)} ${f1(x + 20 + b)},${f1(y - 32)}Q${f1(x + 14)},${f1(y - 12)} ${f1(x + 12)},${f1(y)}Z`} fill={c(front ? "#1b2440" : "#2c3560")} />;
      })}
      {fx.ghostOut > 0.01 && <g transform={`translate(${f1(1385 - out * 250 + (cam.x - 1135) * rush)} ${f1(800 + out * 45 + Math.sin(t * 3) * 7 + (cam.y + 1100 - 845) * rush)}) scale(${(0.62 + out * 1.05 + rush * 5.4).toFixed(3)})`} opacity={Math.min(1, fx.ghostOut * 4)}><Ghost t={t} reach={Math.min(1, fx.ghostOut * 2)} /></g>}
    </g>
  );
};

/** Dark shapes between the camera and the characters. They step aside in close-ups. */
export const HaveliFront: React.FC<BackgroundProps> = ({ t, cam }) => {
  const o = Math.max(0, Math.min(1, (1.75 - cam.zoom) / 0.4));
  if (o === 0) return null;
  return (
    <div style={{ opacity: o }}><Svg blur={2.4}>
      <g transform={layer(cam, 1.35)}>
        <Tree x={-150} y={1130} s={2.5} fill="#0b0a1c" t={t} />
        <Tree x={2210} y={1150} s={2.3} flip fill="#0b0a1c" t={t + 4} />
        <path d={`M-900,1060${R(75).map((i) => `L${-880 + i * 50},${f1(1062 - rand(i) * 34)}L${f1(-866 + i * 50 + noise(t + i, 2) * 8)},${f1(1012 - rand(i + 90) * 46)}L${-850 + i * 50},1066`).join("")}V1500H-900Z`} fill="#0b0a1c" />
      </g>
    </Svg></div>
  );
};
