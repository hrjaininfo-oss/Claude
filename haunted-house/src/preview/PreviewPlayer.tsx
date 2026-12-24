import { Player } from "@remotion/player";
import { MainComposition, type MainProps } from "../Composition";
import { DURATION_IN_FRAMES, VIDEO } from "../config";

/** Embeddable preview for any React page, e.g. the future production dashboard. */
export const PreviewPlayer: React.FC<{ inputProps: MainProps }> = ({ inputProps }) => {
  return (
    <Player
      component={MainComposition}
      inputProps={inputProps}
      durationInFrames={DURATION_IN_FRAMES}
      fps={VIDEO.fps}
      compositionWidth={VIDEO.width}
      compositionHeight={VIDEO.height}
      style={{ width: "100%" }}
      controls
      loop
    />
  );
};
