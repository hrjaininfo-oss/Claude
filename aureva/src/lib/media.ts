import type { StaticImageData } from "next/image";
import hallCoat from "../../public/media/hall-coat.jpg";
import hallGown from "../../public/media/hall-gown.jpg";
import hallOvercoat from "../../public/media/hall-overcoat.jpg";
import essentials from "../../public/media/essentials.jpg";
import classics from "../../public/media/classics.jpg";
import signature from "../../public/media/signature.jpg";
import cloth from "../../public/media/cloth.jpg";
import atelier from "../../public/media/atelier.jpg";
import editorialHer from "../../public/media/editorial-her.jpg";
import editorialHim from "../../public/media/editorial-him.jpg";
import hands from "../../public/media/hands.jpg";
import coatFront from "../../public/media/coat-front.jpg";
import coatWalk from "../../public/media/coat-walk.jpg";
import blazerFront from "../../public/media/blazer-front.jpg";
import blazerBack from "../../public/media/blazer-back.jpg";
import dressFront from "../../public/media/dress-front.jpg";
import dressWalk from "../../public/media/dress-walk.jpg";
import trouserWFront from "../../public/media/trouser-w-front.jpg";
import trouserWWalk from "../../public/media/trouser-w-walk.jpg";
import knitFront from "../../public/media/knit-front.jpg";
import knitSide from "../../public/media/knit-side.jpg";
import gownFront from "../../public/media/gown-front.jpg";
import gownBack from "../../public/media/gown-back.jpg";
import overcoatFront from "../../public/media/overcoat-front.jpg";
import overcoatDetail from "../../public/media/overcoat-detail.jpg";
import shirtFront from "../../public/media/shirt-front.jpg";
import shirtSide from "../../public/media/shirt-side.jpg";
import suitFront from "../../public/media/suit-front.jpg";
import suitSide from "../../public/media/suit-side.jpg";
import poloFront from "../../public/media/polo-front.jpg";
import poloSeated from "../../public/media/polo-seated.jpg";
import trouserMFront from "../../public/media/trouser-m-front.jpg";
import trouserMWalk from "../../public/media/trouser-m-walk.jpg";
import bagFront from "../../public/media/bag-front.jpg";
import bagWorn from "../../public/media/bag-worn.jpg";

/** Every photograph on the site. Replace a file in public/media to replace it everywhere. */
export const media = {
  hallCoat,
  hallGown,
  hallOvercoat,
  essentials,
  classics,
  signature,
  cloth,
  atelier,
  editorialHer,
  editorialHim,
  hands,
  coatFront,
  coatWalk,
  blazerFront,
  blazerBack,
  dressFront,
  dressWalk,
  trouserWFront,
  trouserWWalk,
  knitFront,
  knitSide,
  gownFront,
  gownBack,
  overcoatFront,
  overcoatDetail,
  shirtFront,
  shirtSide,
  suitFront,
  suitSide,
  poloFront,
  poloSeated,
  trouserMFront,
  trouserMWalk,
  bagFront,
  bagWorn,
} satisfies Record<string, StaticImageData>;

export type MediaKey = keyof typeof media;
