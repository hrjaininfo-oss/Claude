import testLips from "../../scenes/test-scene/lipsync.json";
import testScene from "../../scenes/test-scene/scene.json";
import type { LipSync, Scene } from "../engine/types";

/** Every scene of the film. Each one is a separate composition and can be edited and rendered alone. */
export const SCENES = [{ scene: testScene as unknown as Scene, lips: testLips as unknown as LipSync }];
