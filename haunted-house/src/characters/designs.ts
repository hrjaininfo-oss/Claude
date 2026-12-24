import type { CharacterId } from "../engine/types";

/** Model sheet. One entry per character: this is the only place where their look is defined. */
export type Design = {
  name: string;
  skin: string; skinShade: string; blush: string;
  hair: string; hairShade: string; hairLight: string;
  top: string; topShade: string; topDark: string;
  inner: string; innerShade: string;
  legs: string; legsShade: string;
  shoe: string; shoeShade: string; sole: string;
  iris: string;
  outfit: "jacket" | "shirt" | "hoodie";
  hairStyle: "quiff" | "crop" | "curly";
  height: number; build: number; jaw: number; chin: number; browW: number;
  stubble: boolean;
  seed: number;
};

export const DESIGNS: Record<CharacterId, Design> = {
  rahul: {
    name: "राहुल", skin: "#e8a878", skinShade: "#bf7a52", blush: "#e07a5a",
    hair: "#1d1a26", hairShade: "#0e0c14", hairLight: "#4a4c70",
    top: "#2f6fd6", topShade: "#1d4796", topDark: "#16356f", inner: "#f1f0ec", innerShade: "#b9bccb",
    legs: "#3a4058", legsShade: "#262a3d", shoe: "#e9e6df", shoeShade: "#a9a8b0", sole: "#d34b3e",
    iris: "#5a3420", outfit: "jacket", hairStyle: "quiff", height: 1, build: 1, jaw: 0, chin: 0, browW: 8, stubble: false, seed: 1,
  },
  aman: {
    name: "अमन", skin: "#cf8a5c", skinShade: "#9e5f3b", blush: "#c9603f",
    hair: "#231a17", hairShade: "#120d0b", hairLight: "#54423a",
    top: "#d8322f", topShade: "#971d25", topDark: "#74141d", inner: "#f0c9a0", innerShade: "#c08a5c",
    legs: "#a98d62", legsShade: "#78613f", shoe: "#5b3a29", shoeShade: "#3b241a", sole: "#2a1a14",
    iris: "#3b2416", outfit: "shirt", hairStyle: "crop", height: 1.03, build: 1.1, jaw: 7, chin: 3, browW: 10, stubble: true, seed: 2,
  },
  sameer: {
    name: "समीर", skin: "#f0b98c", skinShade: "#cb8a61", blush: "#ea8a6c",
    hair: "#7a4a28", hairShade: "#523019", hairLight: "#b67a45",
    top: "#3fa05a", topShade: "#27703d", topDark: "#1d5730", inner: "#e9e4d4", innerShade: "#b4ae9c",
    legs: "#4d6a94", legsShade: "#33486a", shoe: "#3b3f4d", shoeShade: "#25283a", sole: "#eeeae0",
    iris: "#4d6b3a", outfit: "hoodie", hairStyle: "curly", height: 0.94, build: 0.92, jaw: -5, chin: -3, browW: 7, stubble: false, seed: 3,
  },
};
