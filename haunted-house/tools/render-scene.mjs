#!/usr/bin/env node
// Renders one scene and masters its sound to YouTube loudness.   npm run render:scene -- test-scene
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync } from "node:fs";

const id = process.argv[2] ?? "test-scene";
const { durationSec } = JSON.parse(readFileSync(`scenes/${id}/scene.json`, "utf8"));
const run = (cmd, args) => execFileSync(cmd, args, { stdio: "inherit" });
mkdirSync("renders", { recursive: true });
run("npx", ["remotion", "render", id, `out/${id}.mp4`, "--crf=17", "--log=error"]);
run("ffmpeg", ["-loglevel", "error", "-y", "-i", `out/${id}.mp4`, "-t", String(durationSec), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", `renders/${id}.mp4`]);
console.log(`Done: renders/${id}.mp4`);
