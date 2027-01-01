import {existsSync} from 'node:fs';
import {Config} from '@remotion/cli/config';
// Cloud container ships its own Chromium; elsewhere Remotion downloads one.
const local = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
if (existsSync(local)) Config.setBrowserExecutable(local);
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
Config.setColorSpace('bt709');
