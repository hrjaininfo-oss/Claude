import React from "react";
import { Audio } from "@remotion/media";
import { Sequence, staticFile, useVideoConfig } from "remotion";
import { footfalls } from "../characters/motion";
import type { LipSync, Scene } from "./types";

const lib = (f: string) => staticFile(`audio/library/${f}.wav`);

/** Every sound is its own track in the Studio timeline. Music and ambience dip while someone speaks. */
export const SceneAudio: React.FC<{ scene: Scene; lips: LipSync }> = ({ scene, lips }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const at = (s: number) => Math.max(0, Math.round(s * fps));
  const duck = (f: number) => {
    const t = f / fps;
    let k = 0;
    for (const d of scene.dialogue) k = Math.max(k, Math.min(1, Math.max(0, Math.min((t - d.at + 0.2) / 0.2, (d.at + (lips[d.id]?.duration ?? 1) + 0.35 - t) / 0.35))));
    return 1 - 0.5 * k;
  };
  const end = (f: number) => Math.min(1, (durationInFrames - f) / (fps * 0.4));
  return (
    <>
      <Audio name="Music" src={lib(scene.music.file)} volume={(f) => scene.music.volume * duck(f) * end(f)} />
      {scene.sfx.map((s, i) => (
        <Sequence key={i} name={`SFX ${s.file}`} from={at(s.at)} durationInFrames={s.dur ? at(s.dur) : durationInFrames - at(s.at)} layout="none">
          <Audio src={lib(s.file)} volume={(f) => s.volume * end(f + at(s.at)) * (s.at === 0 ? duck(f) : 1)} />
        </Sequence>
      ))}
      {scene.characters.flatMap((c, ci) => footfalls(c, scene.durationSec).filter((f) => f.at < scene.durationSec - 0.25).map((f, i) => (
        <Sequence key={`${c.id}${i}`} name={`Step ${c.id}`} from={at(f.at)} durationInFrames={6} layout="none">
          <Audio src={lib(`step-${((i + ci) % 4) + 1}`)} volume={scene.footsteps * (f.gait === "run" ? 1.6 : 1) * (c.id === "rahul" ? 1 : 0.7)} />
        </Sequence>
      )))}
      {scene.dialogue.map((d) => (
        <Sequence key={d.id} name={`Voice ${d.by}`} from={at(d.at)} layout="none"><Audio src={staticFile(`audio/${scene.id}/${d.id}.wav`)} /></Sequence>
      ))}
    </>
  );
};
