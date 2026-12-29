"use client";
import { Pause, Play } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { SplitReveal } from "@/components/motion/SplitReveal";
import { gsap, MOTION_OK, useGSAP } from "@/lib/gsap";
import { media } from "@/lib/media";

/** Swap public/video/campaign.{webm,mp4} for the finished film; nothing else needs to change. */
export function CampaignFilm() {
  const root = useRef<HTMLElement>(null);
  const video = useRef<HTMLVideoElement>(null);
  const userPaused = useRef(false);
  const [playing, setPlaying] = useState(false);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(MOTION_OK, () => {
        gsap.fromTo(
          ".film-frame",
          { clipPath: "inset(22% 24% 22% 24%)" },
          { clipPath: "inset(0% 0% 0% 0%)", ease: "none", scrollTrigger: { trigger: root.current, start: "top 85%", end: "top 5%", scrub: 0.6 } },
        );
        gsap.fromTo("video", { scale: 1.2 }, { scale: 1, ease: "none", scrollTrigger: { trigger: root.current, start: "top bottom", end: "bottom top", scrub: true } });
      });
      return () => mm.revert();
    },
    { scope: root },
  );

  // Load and play only while on screen, never against the viewer's wishes
  useEffect(() => {
    const el = video.current!;
    const calm = !window.matchMedia(MOTION_OK).matches;
    const io = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting && !calm && !userPaused.current) void el.play().catch(() => {});
        else if (!entry.isIntersecting) el.pause();
      },
      { threshold: 0.2 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, []);

  const toggle = () => {
    const el = video.current!;
    userPaused.current = !el.paused;
    if (el.paused) void el.play().catch(() => {});
    else el.pause();
  };

  return (
    <section ref={root} aria-label="Campaign film" className="relative bg-ivory">
      <div className="film-frame relative h-[82svh] overflow-hidden bg-ink text-ivory lg:h-svh lg:min-h-150">
        <video
          ref={video}
          muted
          loop
          playsInline
          preload="none"
          poster={media.cloth.src}
          onPlay={() => setPlaying(true)}
          onPause={() => setPlaying(false)}
          aria-label="Campaign film: coats, silk and gowns in late afternoon light"
          className="absolute inset-0 size-full object-cover"
        >
          <source src="/video/campaign.webm" type="video/webm" />
          <source src="/video/campaign.mp4" type="video/mp4" />
        </video>
        <div className="absolute inset-0 bg-linear-to-t from-ink/75 via-ink/25 to-ink/20" />
        <div className="gutter absolute inset-x-0 bottom-24 lg:bottom-32">
          <SplitReveal className="display-hero max-w-[7.5em]">The hour of gold</SplitReveal>
        </div>
        <button type="button" onClick={toggle} className="absolute bottom-6 left-(--gutter) flex min-h-11 items-center gap-3 lg:bottom-12">
          {playing ? <Pause strokeWidth={1.4} className="size-5" aria-hidden="true" /> : <Play strokeWidth={1.4} className="size-5" aria-hidden="true" />}
          {playing ? "Pause film" : "Play film"}
        </button>
      </div>
    </section>
  );
}
