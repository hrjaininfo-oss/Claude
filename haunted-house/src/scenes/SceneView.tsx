import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { BACKGROUNDS } from "../backgrounds";
import { DESIGNS } from "../characters/designs";
import { footfalls, stateAt } from "../characters/motion";
import { Rig } from "../characters/Rig";
import { PaintContext } from "../characters/shapes";
import { Atmosphere } from "../engine/Atmosphere";
import { cameraAt, curve, layer } from "../engine/camera";
import { FONT } from "../engine/font";
import { FLASH, mixLight, NIGHT, tint } from "../engine/light";
import { clamp, f1, rand } from "../engine/math";
import { SceneAudio } from "../engine/SceneAudio";
import type { CharacterTrack, LipSync, Scene } from "../engine/types";

export type SceneProps = { scene: Scene; lips: LipSync; subtitles: boolean };
const flatPaint = { tone: () => "#000", flat: true, light: 1 };

const Dust: React.FC<{ c: CharacterTrack; t: number; end: number }> = ({ c, t, end }) => {
  const steps = React.useMemo(() => footfalls(c, end), [c, end]);
  return <>{steps.filter((s) => t >= s.at && t < s.at + 0.6 && s.gait === "run").flatMap((s, i) => {
    const k = (t - s.at) / 0.6;
    return [0, 1, 2, 3].map((j) => <circle key={`${i}${j}`} cx={f1(s.x + (rand(j + s.at) - 0.2) * 70 * k + 16)} cy={f1(c.y - 4 - rand(j * 3 + s.at) * 34 * k)} r={f1(7 + 20 * k * (0.6 + rand(j)))} fill="#a79fc8" opacity={0.28 * (1 - k)} />);
  })}</>;
};

const Picture: React.FC<SceneProps> = ({ scene, lips }) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const cam = cameraAt(scene, t);
  const e = (n: string) => curve(scene.effects[n], t);
  const fx = { door: e("door"), ghost: e("ghost"), flash: e("flash"), ghostOut: e("ghostOut") };
  const { Back, Ground, Front } = BACKGROUNDS[scene.background];
  const light = mixLight(NIGHT, FLASH, fx.flash);
  const tone = (h: string) => tint(h, light);
  const cast = scene.characters.map((c) => ({ c, d: DESIGNS[c.id], s: stateAt(scene, lips, c, t, DESIGNS[c.id].seed) })).sort((a, b) => a.c.y - b.c.y);
  const bg = { t, cam, fx };
  return (
    <>
      <Back {...bg} />
      <AbsoluteFill>
        <svg viewBox="0 0 1920 1080" width={1920} height={1080}>
          <Ground {...bg} />
          <g transform={layer(cam, 1)}>
            {/* moonlight throws every shadow forward and to the right */}
            <PaintContext.Provider value={flatPaint}>
              {cast.map(({ c, d, s }) => (
                <g key={c.id} opacity={0.34 + fx.flash * 0.25}>
                  <ellipse cx={f1(s.loco.x)} cy={c.y + 2} rx={f1(52 - s.jump * 0.15)} ry={10} />
                  <g transform={`translate(${f1(s.loco.x + s.jump * 0.1)} ${f1(c.y + s.jump * 0.17)}) skewX(32) scale(${f1(s.dir * 100) / 100 * c.scale} ${-0.27 * c.scale})`}><Rig s={{ ...s, torch: false }} d={d} /></g>
                </g>
              ))}
            </PaintContext.Provider>
            {cast.map(({ c, d, s }) => (
              <React.Fragment key={c.id}>
                <Dust c={c} t={t} end={scene.durationSec} />
                <PaintContext.Provider value={{ tone, flat: false, light: s.dir < 0 ? -1 : 1 }}>
                  <g transform={`translate(${f1(s.loco.x)} ${c.y}) scale(${(s.dir * c.scale).toFixed(3)} ${c.scale})`}><Rig s={s} d={d} /></g>
                </PaintContext.Provider>
              </React.Fragment>
            ))}
          </g>
        </svg>
      </AbsoluteFill>
      <Atmosphere t={t} cam={cam} flash={fx.flash} />
      <Front {...bg} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 48%, transparent 52%, rgba(6,4,20,.62) 100%)" }} />
      <AbsoluteFill style={{ background: "#eaf0ff", opacity: clamp(fx.flash - 0.35) * 0.32 }} />
      <AbsoluteFill style={{ background: "#000", opacity: e("black") }} />
    </>
  );
};

const NAME: Record<string, string> = { rahul: "#8fc0ff", aman: "#ff9a92", sameer: "#8fe3a4", narrator: "#ffe3a3" };
const Subtitles: React.FC<SceneProps> = ({ scene, lips }) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const d = scene.dialogue.find((l) => t >= l.at - 0.05 && t < l.at + (lips[l.id]?.duration ?? 2) + 0.25);
  if (!d) return null;
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 52 }}>
      <div style={{ fontFamily: `"${FONT}"`, fontWeight: 700, fontSize: 58, lineHeight: 1.35, color: "#fff", background: "rgba(8,6,24,.62)", borderRadius: 18, padding: "6px 34px 0" }}>
        {d.by !== "narrator" && <span style={{ color: NAME[d.by] }}>{DESIGNS[d.by].name}: </span>}{d.text}
      </div>
    </AbsoluteFill>
  );
};

/** Plays any scene file. All timing, acting and sound comes from scenes/<id>/scene.json. */
export const SceneView: React.FC<SceneProps> = (p) => (
  <AbsoluteFill style={{ background: "#0b0a1c" }}>
    <Picture {...p} />
    {p.subtitles && <Subtitles {...p} />}
    <SceneAudio scene={p.scene} lips={p.lips} />
  </AbsoluteFill>
);
