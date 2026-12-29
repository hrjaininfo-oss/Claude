"use client";
import Image from "next/image";
import { useRef, useState } from "react";
import { cx } from "@/lib/format";
import { productMedia, type ProductImage } from "@/lib/products";

function Photo({ image, sizes, preload }: { image: ProductImage; sizes: string; preload?: boolean }) {
  const [x, y] = (image.focus ?? "50% 50%").split(" ");
  return (
    <Image
      src={productMedia(image.key)}
      alt={image.alt}
      fill
      preload={preload}
      fetchPriority={preload ? "high" : undefined}
      // Detail frames enlarge the original, so ask for proportionally more pixels
      sizes={image.zoom ? sizes.replace(/([\d.]+)vw/g, (_, n) => `${Math.round(Number(n) * image.zoom!)}vw`) : sizes}
      quality={85}
      placeholder="blur"
      className="object-cover"
      style={{ objectPosition: `${x} ${y}`, ...(image.zoom ? { transform: `scale(${image.zoom})`, transformOrigin: `${x} ${y}` } : {}) }}
    />
  );
}

/** A swipeable strip on touch, a two-column contact sheet on desktop. */
export function Gallery({ images, name }: { images: ProductImage[]; name: string }) {
  const strip = useRef<HTMLUListElement>(null);
  const [index, setIndex] = useState(0);
  return (
    <div className="relative" role="group" aria-label={`Photographs of ${name}`}>
      <ul
        ref={strip}
        tabIndex={0}
        onScroll={(e) => setIndex(Math.round(e.currentTarget.scrollLeft / e.currentTarget.clientWidth))}
        className="no-scrollbar flex snap-x snap-mandatory overflow-x-auto lg:grid lg:grid-cols-2 lg:gap-2 lg:overflow-visible"
      >
        {images.map((img, i) => (
          <li key={i} className={cx("relative aspect-3/4 w-full shrink-0 snap-center overflow-hidden bg-linen", images.length % 2 === 1 && i === 0 && "lg:col-span-2 lg:aspect-4/5")}>
            <Photo image={img} preload={i === 0} sizes={images.length % 2 === 1 && i === 0 ? "(min-width: 1024px) 62vw, 100vw" : "(min-width: 1024px) 31vw, 100vw"} />
          </li>
        ))}
      </ul>
      <div className="absolute inset-x-0 bottom-0 flex justify-center lg:hidden">
        {images.map((_, i) => (
          <button
            key={i}
            type="button"
            aria-label={`Photograph ${i + 1} of ${images.length}`}
            aria-current={i === index}
            onClick={() => strip.current?.scrollTo({ left: i * strip.current.clientWidth, behavior: "smooth" })}
            className="grid h-11 w-9 place-items-center"
          >
            <span className={cx("h-0.5 w-full transition-colors duration-300", i === index ? "bg-ink" : "bg-ink/25")} />
          </button>
        ))}
      </div>
    </div>
  );
}
