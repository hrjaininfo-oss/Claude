import { Attitude } from "@/components/home/Attitude";
import { BestSellers } from "@/components/home/BestSellers";
import { BrandStory } from "@/components/home/BrandStory";
import { CampaignFilm } from "@/components/home/CampaignFilm";
import { CollectionReel } from "@/components/home/CollectionReel";
import { Hero } from "@/components/home/Hero";
import { NewExpression } from "@/components/home/NewExpression";
import { Newsletter } from "@/components/home/Newsletter";

export default function Home() {
  return (
    <>
      <Hero />
      <NewExpression />
      <Attitude />
      <CollectionReel />
      <CampaignFilm />
      <BestSellers />
      <BrandStory />
      <Newsletter />
    </>
  );
}
