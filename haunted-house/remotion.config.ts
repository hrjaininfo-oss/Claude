/**
 * Note: When using the Node.JS APIs, the config file
 * doesn't apply. Instead, pass options directly to the APIs.
 *
 * All configuration options: https://remotion.dev/docs/config
 */

import { existsSync } from "node:fs";
import { Config } from "@remotion/cli/config";

Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setDefaultPremountInSeconds(2);

// Remotion downloads its own Chrome Headless Shell when none is given.
// Offline or cloud machines can use an installed one instead (REMOTION_BROWSER overrides the path).
const browser = process.env.REMOTION_BROWSER ?? "/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell";
if (existsSync(browser)) Config.setBrowserExecutable(browser);
