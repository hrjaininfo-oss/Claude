import { cancelRender, continueRender, delayRender, staticFile } from "remotion";

export const FONT = "Baloo 2";
if (typeof document !== "undefined") {
  const wait = delayRender("Loading Hindi font");
  Promise.all(
    [["devanagari", "U+0900-097F,U+200C-200D,U+25CC"], ["latin", "U+0000-00FF,U+2013-2026"]].map(([n, unicodeRange]) =>
      new FontFace(FONT, `url(${staticFile(`fonts/baloo-2-${n}-700-normal.woff2`)})`, { weight: "700", unicodeRange }).load().then((f) => document.fonts.add(f)),
    ),
  ).then(() => continueRender(wait)).catch(cancelRender);
}
