import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export type MainProps = { title: string; subtitle: string };

export const MainComposition: React.FC<MainProps> = ({ title, subtitle }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(160deg, #0d1030 0%, #2b2358 60%, #57407a 100%)",
        color: "white",
        fontFamily: "sans-serif",
        alignItems: "center",
        justifyContent: "center",
        opacity: interpolate(frame, [durationInFrames - fps, durationInFrames - 1], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        }),
      }}
    >
      <div
        style={{
          fontSize: 150,
          fontWeight: 800,
          opacity: interpolate(frame, [0, fps], [0, 1], { extrapolateRight: "clamp" }),
          translate: interpolate(frame, [0, 1.5 * fps], ["0px 80px", "0px 0px"], {
            extrapolateRight: "clamp",
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
        }}
      >
        {title}
      </div>
      <div
        style={{
          fontSize: 52,
          marginTop: 20,
          opacity: interpolate(frame, [fps, 2 * fps], [0, 0.85], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
        }}
      >
        {subtitle}
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          bottom: 0,
          height: 12,
          background: "#ffd27a",
          width: interpolate(frame, [0, durationInFrames - 1], ["0%", "100%"]),
        }}
      />
    </AbsoluteFill>
  );
};
