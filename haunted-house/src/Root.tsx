import { Composition } from "remotion";
import { MainComposition } from "./Composition";
import { DURATION_IN_FRAMES, VIDEO } from "./config";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Main"
      component={MainComposition}
      durationInFrames={DURATION_IN_FRAMES}
      fps={VIDEO.fps}
      width={VIDEO.width}
      height={VIDEO.height}
      defaultProps={{ title: "Animato Studio", subtitle: "1920 × 1080 · 24 FPS · 30 seconds" }}
    />
  );
};
