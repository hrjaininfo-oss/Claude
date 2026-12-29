import { ButtonLink } from "@/components/ui/Button";

export default function NotFound() {
  return (
    <div className="gutter flex min-h-svh flex-col items-start justify-center gap-8 pt-24">
      <h1 className="display-xl max-w-[12ch]">This page has left the rail.</h1>
      <p className="lede max-w-md">The link may be old, or the piece may have sold out for good.</p>
      <ButtonLink href="/shop">Shop everything</ButtonLink>
    </div>
  );
}
