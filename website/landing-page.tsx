import type { Metadata } from "next";
import { setRequestLocale } from "next-intl/server";
import { canonicalUrl, hreflangAlternates } from "@/lib/seo";
import Landing from "./Landing";
type Props = {params: Promise<{locale:string}>};
export async function generateMetadata({params}:Props):Promise<Metadata>{const {locale}=await params;const de=locale==="de";return {title:de?"Bitcoin verschenken":"Give Bitcoin",description:de?"Bitcoin verschenken: Gestalte einen Gutschein oder entdecke das Uncle Jim Wallet.":"Give Bitcoin: create a gift voucher or discover the Uncle Jim Wallet.",alternates:{canonical:canonicalUrl(locale,"bitcoin-lightning-verschenken"),languages:hreflangAlternates("bitcoin-lightning-verschenken")}};}
export default async function Page({params}:Props){const {locale}=await params;setRequestLocale(locale);return <Landing locale={locale==="de"?"de":"en"}/>;}
