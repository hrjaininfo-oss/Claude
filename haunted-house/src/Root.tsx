import { Composition, Folder } from "remotion";
import { MainComposition } from "./Composition";
import { SCENES } from "./scenes";
import { SceneView } from "./scenes/SceneView";
import { CharacterSheet } from "./scenes/CharacterSheet";
import { DURATION_IN_FRAMES, VIDEO } from "./config";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Main"
        component={MainComposition}
        durationInFrames={DURATION_IN_FRAMES}
        fps={VIDEO.fps}
        width={VIDEO.width}
        height={VIDEO.height}
        defaultProps={{
          title: "Animato Studio",
          subtitle: "1920 × 1080 · 24 FPS · 30 seconds",
        }}
      />
      <Folder name="Scenes">
        {SCENES.map(({ scene, lips }) => (
          <Composition
            key={scene.id}
            id={scene.id}
            component={SceneView}
            durationInFrames={Math.round(scene.durationSec * VIDEO.fps)}
            fps={VIDEO.fps}
            width={VIDEO.width}
            height={VIDEO.height}
            defaultProps={{ scene, lips, subtitles: true }}
          />
        ))}
      </Folder>
      <Folder name="Characters">
        {(["rahul", "aman", "sameer"] as const).map((character) => (
          <Composition
            key={character}
            id={`Sheet-${character}`}
            component={CharacterSheet}
            durationInFrames={96}
            fps={VIDEO.fps}
            width={VIDEO.width}
            height={VIDEO.height}
            defaultProps={{ character }}
          />
        ))}
      </Folder>
    </>
  );
};
