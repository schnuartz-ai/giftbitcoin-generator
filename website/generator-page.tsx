import type { Metadata } from "next";
import { setRequestLocale } from "next-intl/server";
import { canonicalUrl, hreflangAlternates } from "@/lib/seo";
import GiftGenerator from "../GiftGenerator";
import GeneratorFoldingGuide from "../GeneratorFoldingGuide";
import GeneratorOffline from "../GeneratorOffline";
type Props = {params: Promise<{locale:string}>};
export async function generateMetadata({params}:Props):Promise<Metadata>{const {locale}=await params;const de=locale==="de";return {title:de?"Bitcoin-Gutschein erstellen":"Create a Bitcoin voucher",description:de?"Gestalte einen druckbaren Gutschein mit einem Blitz-Geschenklink oder Cashu-Token – vollständig im Browser, offline nutzbar.":"Create a printable voucher with a Blitz gift link or Cashu token – entirely in your browser, works offline.",alternates:{canonical:canonicalUrl(locale,"bitcoin-lightning-verschenken/generator"),languages:hreflangAlternates("bitcoin-lightning-verschenken/generator")}};}
export default async function Page({params}:Props){const {locale}=await params;setRequestLocale(locale);return <main><GiftGenerator locale={locale==="de"?"de":"en"}/><GeneratorFoldingGuide locale={locale}/><GeneratorOffline locale={locale==="de"?"de":"en"}/></main>;}
