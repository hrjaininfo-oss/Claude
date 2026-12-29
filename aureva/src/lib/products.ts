import { media, type MediaKey } from "./media";

export type Department = "women" | "men";
export type Category = "Outerwear" | "Tailoring" | "Dresses" | "Knitwear" | "Shirts" | "Trousers" | "Accessories";
export type CollectionSlug = "the-essentials" | "modern-classics" | "signature-collection";

export interface Colour {
  name: string;
  hex: string;
}

export interface ProductImage {
  key: MediaKey;
  alt: string;
  /** object-position for the 3:4 crop; also drives the detail view */
  focus?: string;
  /** Magnification for detail frames cut from a full-resolution photograph */
  zoom?: number;
}

export interface Product {
  slug: string;
  sku: string;
  name: string;
  departments: Department[];
  category: Category;
  collection: CollectionSlug;
  /** Whole rupees, inclusive of taxes */
  price: number;
  compareAt?: number;
  colours: Colour[];
  /** The colour photographed */
  shownIn: string;
  sizes: string[];
  sizeGuide: "women" | "men" | null;
  summary: string;
  description: string;
  details: string[];
  care: string;
  fit: string;
  images: ProductImage[];
  isNew?: boolean;
  bestSeller?: boolean;
  addedOn: string;
}

const C = {
  ivory: { name: "Ivory", hex: "#EFE8DB" },
  black: { name: "Black", hex: "#17161A" },
  champagne: { name: "Champagne", hex: "#D3BE9C" },
  oatmeal: { name: "Oatmeal", hex: "#CBBDAA" },
  sand: { name: "Sand", hex: "#BFA98A" },
  taupe: { name: "Taupe", hex: "#857668" },
} satisfies Record<string, Colour>;

const WOMEN = ["XS", "S", "M", "L", "XL"];
const MEN = ["S", "M", "L", "XL", "XXL"];

export const products: Product[] = [
  {
    slug: "aurelian-wool-coat",
    sku: "AUR-W-OC-001",
    name: "Aurelian Wool Coat",
    departments: ["women"],
    category: "Outerwear",
    collection: "signature-collection",
    price: 64900,
    colours: [C.ivory, C.black],
    shownIn: "Ivory",
    sizes: WOMEN,
    sizeGuide: "women",
    summary: "A floor-skimming wrap coat with a wide, sculpted lapel.",
    description:
      "Cut long and closed with a single tie, the Aurelian is the coat the collection is built around. The lapel is wide enough to frame the face, the shoulder is softly set, and the hem moves when you do.",
    details: ["Double-faced wool", "Self-tie belt", "Two welt pockets", "Calf-length"],
    care: "Dry clean only. Rest on a shaped hanger between wears.",
    fit: "Relaxed through the body. Take your usual size; size down for a closer wrap.",
    images: [
      { key: "coatFront", alt: "Model facing forward in the ivory Aurelian wrap coat over black knit and trousers" },
      { key: "coatWalk", alt: "Side view of the Aurelian coat in motion" },
      { key: "coatFront", alt: "Detail of the wide lapel and tie belt", focus: "50% 32%", zoom: 2.3 },
      { key: "hallCoat", alt: "The Aurelian coat in a sunlit travertine hall", focus: "76% 50%" },
    ],
    isNew: true,
    addedOn: "2026-12-10",
  },
  {
    slug: "solene-silk-dress",
    sku: "AUR-W-DR-002",
    name: "Solène Silk Dress",
    departments: ["women"],
    category: "Dresses",
    collection: "signature-collection",
    price: 42000,
    colours: [C.champagne, C.black],
    shownIn: "Champagne",
    sizes: WOMEN,
    sizeGuide: "women",
    summary: "Bias-cut silk satin with a draped neckline and long sleeves.",
    description:
      "Cut on the bias so the satin follows the body without holding it. A softly draped neck and a full sleeve gathered at the cuff keep the line composed from every side.",
    details: ["Silk satin, bias cut", "Draped high neckline", "Buttoned cuffs", "Midi length"],
    care: "Dry clean only. Steam from the reverse.",
    fit: "Skims the body. Take your usual size.",
    images: [
      { key: "dressFront", alt: "Model in the champagne Solène silk midi dress" },
      { key: "dressWalk", alt: "Side view of the Solène dress with the skirt in motion" },
      { key: "dressFront", alt: "Detail of the draped silk neckline and sleeve", focus: "48% 30%", zoom: 2.3 },
    ],
    isNew: true,
    bestSeller: true,
    addedOn: "2026-12-08",
  },
  {
    slug: "corvin-overcoat",
    sku: "AUR-M-OC-003",
    name: "Corvin Overcoat",
    departments: ["men"],
    category: "Outerwear",
    collection: "modern-classics",
    price: 68000,
    colours: [C.black, C.sand],
    shownIn: "Black",
    sizes: MEN,
    sizeGuide: "men",
    summary: "A double-breasted overcoat with a broad peak lapel.",
    description:
      "The proportions of a classic greatcoat, pared back. Six buttons, a broad peak lapel and a clean length that falls just below the knee. Made to go over tailoring without straining at the shoulder.",
    details: ["Heavy brushed wool", "Double-breasted, six buttons", "Peak lapel", "Centre back vent"],
    care: "Dry clean only. Brush after wear.",
    fit: "Cut to layer over a jacket. Take your usual size.",
    images: [
      { key: "overcoatFront", alt: "Model facing forward in the black Corvin overcoat with an ivory roll-neck" },
      { key: "overcoatDetail", alt: "Three-quarter view of the Corvin overcoat with the collar raised" },
      { key: "overcoatFront", alt: "Detail of the double-breasted front and peak lapel", focus: "50% 30%", zoom: 2.3 },
      { key: "hallOvercoat", alt: "The Corvin overcoat beside a travertine pillar", focus: "76% 50%" },
    ],
    isNew: true,
    addedOn: "2026-12-12",
  },
  {
    slug: "meridian-tuxedo-blazer",
    sku: "AUR-W-TL-004",
    name: "Meridian Tuxedo Blazer",
    departments: ["women"],
    category: "Tailoring",
    collection: "modern-classics",
    price: 48500,
    colours: [C.black, C.ivory],
    shownIn: "Black",
    sizes: WOMEN,
    sizeGuide: "women",
    summary: "A single-button evening jacket with satin peak lapels.",
    description:
      "One button, a satin lapel, and a waist shaped by the seams rather than the darts. The Meridian is evening tailoring sharp enough to wear with nothing else to prove.",
    details: ["Fine wool with satin facing", "Single-button closure", "Flap pockets", "Fully lined"],
    care: "Dry clean only.",
    fit: "Tailored through the waist. Take your usual size.",
    images: [
      { key: "blazerFront", alt: "Model in the black Meridian tuxedo blazer with straight trousers" },
      { key: "blazerBack", alt: "Back view of the Meridian blazer showing the centre seam" },
      { key: "blazerFront", alt: "Detail of the satin peak lapel and single button", focus: "50% 30%", zoom: 2.4 },
    ],
    isNew: true,
    addedOn: "2026-12-05",
  },
  {
    slug: "oriel-pleated-trouser",
    sku: "AUR-W-TR-005",
    name: "Oriel Pleated Trouser",
    departments: ["women"],
    category: "Trousers",
    collection: "the-essentials",
    price: 24500,
    colours: [C.ivory, C.black, C.taupe],
    shownIn: "Ivory",
    sizes: WOMEN,
    sizeGuide: "women",
    summary: "High-waisted, deeply pleated and wide to the floor.",
    description:
      "Two deep pleats open from a high waistband into a full, straight leg. The weight of the wool keeps the line long and the crease where it should be.",
    details: ["Mid-weight wool", "High waistband", "Double front pleats", "Side pockets"],
    care: "Dry clean, or hand wash cold and hang to dry.",
    fit: "High rise, wide leg. Take your usual size.",
    images: [
      { key: "trouserWFront", alt: "Model in ivory Oriel pleated trousers with a black fine-knit top" },
      { key: "trouserWWalk", alt: "Side view of the Oriel trousers mid-stride" },
      { key: "trouserWFront", alt: "Detail of the waistband and deep front pleats", focus: "50% 46%", zoom: 2.4 },
    ],
    bestSeller: true,
    addedOn: "2026-10-02",
  },
  {
    slug: "halden-cashmere-knit",
    sku: "AUR-W-KN-006",
    name: "Halden Cashmere Knit",
    departments: ["women"],
    category: "Knitwear",
    collection: "the-essentials",
    price: 25900,
    compareAt: 28900,
    colours: [C.oatmeal, C.ivory, C.black],
    shownIn: "Oatmeal",
    sizes: WOMEN,
    sizeGuide: "women",
    summary: "An oversized roll-neck with a deep, folded collar.",
    description:
      "Spun soft, knitted dense. The collar folds twice and stays there, the shoulder drops, and the rib at the cuff holds a pushed-up sleeve in place.",
    details: ["Cashmere", "Double-fold roll-neck", "Dropped shoulder", "Ribbed cuff and hem"],
    care: "Hand wash cold with a wool detergent. Dry flat.",
    fit: "Intentionally oversized. Size down for a neater fit.",
    images: [
      { key: "knitFront", alt: "Model in the oatmeal Halden cashmere roll-neck with beige trousers" },
      { key: "knitSide", alt: "Side profile of the Halden knit with folded arms, showing the ribbed cuff" },
      { key: "knitFront", alt: "Detail of the double-fold collar", focus: "50% 22%", zoom: 2.2 },
    ],
    bestSeller: true,
    addedOn: "2026-09-18",
  },
  {
    slug: "vesper-column-gown",
    sku: "AUR-W-DR-007",
    name: "Vesper Column Gown",
    departments: ["women"],
    category: "Dresses",
    collection: "signature-collection",
    price: 72000,
    colours: [C.black],
    shownIn: "Black",
    sizes: WOMEN,
    sizeGuide: "women",
    summary: "A floor-length column in black crepe, covered from neck to wrist.",
    description:
      "An evening gown that says less. High at the neck, long at the wrist, and drawn in one unbroken line to the floor. The crepe is heavy enough to fall straight and quiet enough to move without sound.",
    details: ["Silk-blend crepe", "High neckline", "Long fitted sleeves", "Concealed back zip"],
    care: "Dry clean only.",
    fit: "Close through the body. Take your usual size.",
    images: [
      { key: "gownFront", alt: "Model in the black Vesper column gown" },
      { key: "gownBack", alt: "Back view of the Vesper gown with a trailing hem" },
      { key: "gownFront", alt: "Detail of the high neckline and fitted sleeve", focus: "50% 26%", zoom: 2.4 },
      { key: "hallGown", alt: "The Vesper gown in a travertine colonnade", focus: "74% 50%" },
    ],
    addedOn: "2026-11-14",
  },
  {
    slug: "lido-linen-shirt",
    sku: "AUR-M-SH-008",
    name: "Lido Linen Shirt",
    departments: ["men"],
    category: "Shirts",
    collection: "the-essentials",
    price: 14900,
    colours: [C.ivory, C.black],
    shownIn: "Ivory",
    sizes: MEN,
    sizeGuide: "men",
    summary: "A washed linen shirt with a clean band collar.",
    description:
      "Linen washed until it relaxes, then cut with a band collar and nothing else to distract from it. Wear it tucked and buttoned, or open over a vest when the heat arrives.",
    details: ["Washed linen", "Band collar", "Tonal buttons", "Curved hem"],
    care: "Machine wash cold. Iron damp, or leave it creased.",
    fit: "Relaxed. Take your usual size.",
    images: [
      { key: "shirtFront", alt: "Model in the ivory Lido band-collar linen shirt and taupe trousers" },
      { key: "shirtSide", alt: "Side profile of the Lido shirt, adjusting a rolled cuff" },
      { key: "shirtFront", alt: "Detail of the band collar and linen weave", focus: "50% 30%", zoom: 2.2 },
    ],
    bestSeller: true,
    addedOn: "2026-08-21",
  },
  {
    slug: "astor-double-breasted-suit",
    sku: "AUR-M-TL-009",
    name: "Astor Double-Breasted Suit",
    departments: ["men"],
    category: "Tailoring",
    collection: "modern-classics",
    price: 84000,
    colours: [C.sand, C.black],
    shownIn: "Sand",
    sizes: MEN,
    sizeGuide: "men",
    summary: "A softly built suit with a wide lapel and pleated trousers.",
    description:
      "Tailoring with the stiffness taken out. The jacket is lightly structured and closes across the body; the trousers are pleated and sit easy at the waist. Sold as a set, and just as good apart.",
    details: ["Wool twill", "Double-breasted jacket", "Wide peak lapel", "Pleated trousers included"],
    care: "Dry clean only. Clean both pieces together.",
    fit: "Relaxed tailoring. Take your usual size.",
    images: [
      { key: "suitFront", alt: "Model in the sand Astor double-breasted suit with a black knit" },
      { key: "suitSide", alt: "Three-quarter view of the Astor jacket worn open" },
      { key: "suitFront", alt: "Detail of the wide lapel and buttons", focus: "50% 30%", zoom: 2.4 },
    ],
    addedOn: "2026-11-02",
  },
  {
    slug: "rhone-merino-polo",
    sku: "AUR-M-KN-010",
    name: "Rhône Merino Polo",
    departments: ["men"],
    category: "Knitwear",
    collection: "the-essentials",
    price: 16500,
    colours: [C.black, C.ivory, C.taupe],
    shownIn: "Black",
    sizes: MEN,
    sizeGuide: "men",
    summary: "A fine-gauge knitted polo with a soft open collar.",
    description:
      "Fine merino knitted close, with a collar that lies flat under a jacket and holds its shape without one. The piece you reach for when a shirt is too much.",
    details: ["Fine-gauge merino", "Knitted collar", "Buttoned placket", "Ribbed hem"],
    care: "Hand wash cold. Dry flat.",
    fit: "Neat, not tight. Take your usual size.",
    images: [
      { key: "poloFront", alt: "Model in the black Rhône merino polo and ivory trousers" },
      { key: "poloSeated", alt: "Model seated in the Rhône polo, looking to the side" },
      { key: "poloFront", alt: "Detail of the open knitted collar", focus: "50% 26%", zoom: 2.2 },
    ],
    bestSeller: true,
    addedOn: "2026-09-30",
  },
  {
    slug: "ellis-wide-trouser",
    sku: "AUR-M-TR-011",
    name: "Ellis Wide Trouser",
    departments: ["men"],
    category: "Trousers",
    collection: "modern-classics",
    price: 18900,
    compareAt: 21500,
    colours: [C.taupe, C.black],
    shownIn: "Taupe",
    sizes: MEN,
    sizeGuide: "men",
    summary: "Double-pleated wool trousers with a long, clean break.",
    description:
      "A generous leg, two pleats and a hem that rests on the shoe. The Ellis gives a plain knit the presence of a suit.",
    details: ["Mid-weight wool", "Double front pleats", "Extended waistband tab", "Unlined"],
    care: "Dry clean only.",
    fit: "High rise, wide leg. Take your usual size.",
    images: [
      { key: "trouserMFront", alt: "Model in taupe Ellis wide trousers with a black crewneck" },
      { key: "trouserMWalk", alt: "Side view of the Ellis trousers mid-stride" },
      { key: "trouserMFront", alt: "Detail of the waistband and pleats", focus: "50% 48%", zoom: 2.4 },
    ],
    bestSeller: true,
    addedOn: "2026-10-16",
  },
  {
    slug: "arc-leather-tote",
    sku: "AUR-A-BG-012",
    name: "Arc Leather Tote",
    departments: ["women", "men"],
    category: "Accessories",
    collection: "modern-classics",
    price: 38500,
    colours: [C.black],
    shownIn: "Black",
    sizes: ["One Size"],
    sizeGuide: null,
    summary: "A structured calfskin tote with arched handles.",
    description:
      "Clean sides, a firm base and handles drawn in a single arc. Large enough for a laptop, quiet enough for the evening after.",
    details: ["Smooth calfskin", "Arched top handles", "Interior zip pocket", "Protective base studs"],
    care: "Wipe with a soft dry cloth. Condition twice a year.",
    fit: "H 32 × W 34 × D 14 cm",
    images: [
      { key: "bagFront", alt: "Black Arc leather tote standing on a travertine block" },
      { key: "bagWorn", alt: "The Arc tote carried against an ivory wool coat" },
      { key: "bagFront", alt: "Detail of the calfskin and handle stitching", focus: "50% 45%", zoom: 2 },
    ],
    bestSeller: true,
    addedOn: "2026-10-28",
  },
];

export interface Collection {
  slug: CollectionSlug;
  title: string;
  line: string;
  description: string;
  image: MediaKey;
  alt: string;
  focus: string;
  /** Whether type over the photograph should be ivory or ink */
  tone: "light" | "dark";
}

export const collections: Collection[] = [
  {
    slug: "the-essentials",
    title: "The Essentials",
    line: "Knitwear, linen and trousers to build everything else around.",
    description:
      "The pieces worn twice a week for years. Cashmere, washed linen and pleated wool in colours that never argue with each other.",
    image: "essentials",
    alt: "Model seated on a travertine block in an oatmeal roll-neck and ivory trousers",
    focus: "72% 50%",
    tone: "dark",
  },
  {
    slug: "modern-classics",
    title: "Modern Classics",
    line: "Tailoring with the stiffness taken out.",
    description:
      "Overcoats, tuxedo jackets and double-breasted suits, redrawn with softer shoulders and longer lines.",
    image: "classics",
    alt: "Two models in tailoring in a sunlit plaster courtyard",
    focus: "68% 50%",
    tone: "dark",
  },
  {
    slug: "signature-collection",
    title: "Signature Collection",
    line: "Silk, crepe and the coat that started it.",
    description:
      "The clearest expression of the house. A small group of pieces for the evenings that matter, made to be kept.",
    image: "signature",
    alt: "Model in a champagne silk gown with a length of silk billowing behind her",
    focus: "78% 50%",
    tone: "light",
  },
];

const bySlug = new Map(products.map((p) => [p.slug, p]));

export const getProduct = (slug: string) => bySlug.get(slug);
export const getCollection = (slug: string) => collections.find((c) => c.slug === slug);
export const newArrivals = products.filter((p) => p.isNew);
export const bestSellers = products.filter((p) => p.bestSeller);

export const variantId = (slug: string, colour: string, size: string) => `${slug}::${colour}::${size}`;

export const isValidVariant = (slug: string, colour: string, size: string) => {
  const p = getProduct(slug);
  return !!p && p.colours.some((c) => c.name === colour) && p.sizes.includes(size);
};

export const discountPercent = (p: Product) =>
  p.compareAt ? Math.round((1 - p.price / p.compareAt) * 100) : 0;

export function relatedProducts(product: Product, count = 4) {
  const score = (p: Product) =>
    (p.collection === product.collection ? 2 : 0) +
    (p.departments.some((d) => product.departments.includes(d)) ? 3 : 0) +
    (p.category !== product.category ? 1 : 0);
  return products
    .filter((p) => p.slug !== product.slug)
    .sort((a, b) => score(b) - score(a))
    .slice(0, count);
}

export function searchProducts(query: string, list: Product[] = products) {
  const terms = query.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").split(/\s+/).filter(Boolean);
  if (!terms.length) return [];
  return list.filter((p) => {
    const words = [p.name, p.category, p.summary, ...p.departments, ...p.colours.map((c) => c.name), ...p.details, p.collection]
      .join(" ")
      .toLowerCase()
      .normalize("NFD")
      .replace(/\p{M}/gu, "")
      .split(/[^a-z0-9]+/);
    // Per word, so "men" does not return "women". Longer terms also match endings ("coats" finds "overcoat").
    return terms.every((t) => {
      const stem = t.length > 3 ? t.replace(/s$/, "") : t;
      return words.some((w) => w.startsWith(stem) || (stem.length > 3 && w.endsWith(stem)));
    });
  });
}

export const heroLooks: { image: MediaKey; alt: string; product: string; focus: string }[] = [
  { image: "hallCoat", alt: "Model in a long ivory wool coat crossing a sunlit travertine hall", product: "aurelian-wool-coat", focus: "74% 50%" },
  { image: "hallGown", alt: "Model in a black column gown walking through a travertine colonnade", product: "vesper-column-gown", focus: "73% 50%" },
  { image: "hallOvercoat", alt: "Model in a black double-breasted overcoat leaning beside a travertine pillar", product: "corvin-overcoat", focus: "77% 50%" },
];

export const productMedia = (key: MediaKey) => media[key];
