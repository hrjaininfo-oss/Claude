"use client";
import { useEffect } from "react";
import { Button } from "@/components/ui/Button";

export default function ErrorPage({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  useEffect(() => console.error(error), [error]);
  return (
    <div className="gutter flex min-h-svh flex-col items-start justify-center gap-8 pt-24">
      <h1 className="display-xl max-w-[12ch]">Something came undone.</h1>
      <p className="lede max-w-md">This page failed to load. Your bag is safe.</p>
      <Button onClick={reset}>Try again</Button>
    </div>
  );
}
