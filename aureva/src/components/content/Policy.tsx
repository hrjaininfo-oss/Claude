import type { ReactNode } from "react";
import { SplitReveal } from "@/components/motion/SplitReveal";

export interface PolicySection {
  title: string;
  body: ReactNode;
}

const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-");

export function Policy({ title, updated, sections }: { title: string; updated: string; sections: PolicySection[] }) {
  return (
    <div className="gutter pt-36 pb-(--section) lg:pt-44">
      <SplitReveal as="h1" onLoad className="display-lg">
        {title}
      </SplitReveal>
      <p className="mt-5 text-stone">Last updated {updated}</p>
      <div className="mt-14 grid gap-x-16 gap-y-10 lg:grid-cols-[16rem_1fr]">
        <nav aria-label="On this page" className="h-fit lg:sticky lg:top-28">
          <ul className="space-y-1">
            {sections.map((s) => (
              <li key={s.title}>
                <a href={`#${slug(s.title)}`} className="draw-line inline-block py-1 text-stone">
                  {s.title}
                </a>
              </li>
            ))}
          </ul>
        </nav>
        <div className="max-w-[68ch] space-y-12">
          {sections.map((s) => (
            <section key={s.title} id={slug(s.title)} className="scroll-mt-28">
              <h2 className="display-md mb-4">{s.title}</h2>
              <div className="space-y-4 [&_ul]:list-disc [&_ul]:space-y-1.5 [&_ul]:pl-5">{s.body}</div>
            </section>
          ))}
        </div>
      </div>
    </div>
  );
}
