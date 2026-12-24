/** Video format shared by every composition. */
export const VIDEO = { width: 1920, height: 1080, fps: 24, durationInSeconds: 30 } as const;
export const DURATION_IN_FRAMES = VIDEO.durationInSeconds * VIDEO.fps;
