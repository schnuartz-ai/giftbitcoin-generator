"use client";

import { useEffect, useState } from "react";
import styles from "./landing.module.css";
import { isChristmasSeason } from "./season";

type Props = { locale: "de" | "en" };

export default function Landing({ locale }: Props) {
  const de = locale === "de";
  const [christmas, setChristmas] = useState(false);
  useEffect(() => {
    const updateSeason = () => {
      setChristmas(isChristmasSeason(new Date()));
    };
    updateSeason();
    const interval = window.setInterval(updateSeason, 15 * 60 * 1000);
    document.addEventListener("visibilitychange", updateSeason);
    return () => { window.clearInterval(interval); document.removeEventListener("visibilitychange", updateSeason); };
  }, []);
  const finishedImage = `/giftbitcoin-generator/folded-voucher-${christmas ? "christmas" : "bitcoin"}.png`;
  const openedImage = `/giftbitcoin-generator/${christmas ? "christmas-demo-qr.png" : "bitcoin-demo-qr.png"}`;
  const foldingVideo = `/giftbitcoin-generator/${christmas ? "folding-guide.mp4?v=blender-fold-2" : "folding-guide-bitcoin.mp4"}`;
  const generator = de ? "/de/bitcoin-lightning-verschenken/generator" : "/gift-bitcoin-lightning/generator";
  const uncleJim = de ? "/de/uncle-jim-wallet" : "/uncle-jim-wallet";
  return (
    <main id="main-content" className={styles.root}>
      <div className={styles.wrap}>
        <section className={styles.hero}>
          <div className={styles.heroCopy}>
            <h1>{de ? "Bitcoin verschenken" : "Give the gift of Bitcoin"}</h1>
            <p>{de ? "Ein Geschenk, das neugierig macht: Gestalte einen Bitcoin-Gutschein zum Falten oder hilf jemandem, Bitcoin selbst aufzubewahren." : "A gift that sparks curiosity: create a foldable Bitcoin voucher or help someone hold their own bitcoin."}</p>
            <div className={styles.actions}>
              <a className={styles.button} href={generator}>{de ? "Gutschein gestalten" : "Create a voucher"}</a>
              <a className={styles.outline} href={uncleJim}>{de ? "Uncle Jim Wallet entdecken" : "Explore Uncle Jim Wallet"}</a>
            </div>
          </div>
          <div className={styles.heroVisual}>
            <figure className={styles.finished}><img src={finishedImage} alt={de ? (christmas ? "Gefalteter Weihnachtsgutschein" : "Gefalteter Bitcoin-Gutschein") : (christmas ? "Folded Christmas voucher" : "Folded Bitcoin voucher")}/><figcaption>{de ? "So kann dein Gutschein aussehen" : "Your finished voucher"}</figcaption></figure>
            <figure className={styles.opened}><img src={openedImage} alt={de ? "Geöffnete Gutscheinvorlage mit einem Beispiel-QR-Code" : "Open voucher template with an example QR code"}/><figcaption>{de ? "Die Vorlage mit Beispiel-QR-Code" : "The template with a sample QR code"}</figcaption></figure>
          </div>
        </section>
        <section className={styles.section}>
          <h2>{de ? "Zwei Wege, Bitcoin zu verschenken" : "Two ways to give Bitcoin"}</h2>
          <p className={styles.intro}>{de ? "Wähle, was zu deinem Geschenk und der beschenkten Person passt." : "Choose the approach that suits your gift and its recipient."}</p>
          <div className={styles.options}>
            <article className={styles.option}>
              <div><h3>{de ? "Ein Gutschein zum Einlösen" : "A redeemable voucher"}</h3><p>{de ? "Erstelle in Blitz Wallet ein Geschenk oder sende einen Cashu-Token. Mit unserem Generator wird daraus ein Gutschein zum Ausdrucken und Falten." : "Create a gift in Blitz Wallet or send a Cashu token. Turn it into a printable, foldable voucher with the generator."}</p><a href={generator}>{de ? "Zum Gutschein-Generator" : "Open the voucher generator"} <span aria-hidden="true">→</span></a></div>
              <img className={styles.voucherThumb} src="/giftbitcoin-generator/bitcoin-demo-qr.png" alt={de ? "Bitcoin-Gutschein mit Beispiel-QR-Code" : "Bitcoin voucher with a sample QR code"} loading="lazy"/>
            </article>
            <article className={`${styles.option} ${styles.uncleOption}`}>
              <div><h3>Uncle Jim Wallet</h3><p>{de ? "Hilf Freunden oder Familie beim Einstieg in die Selbstverwahrung. Das Uncle Jim Wallet ist wie eine Bitcoin-Spardose für längeres Aufbewahren." : "Help friends or family get started with self-custody. The Uncle Jim Wallet is like a Bitcoin piggy bank for longer-term storage."}</p><a href={uncleJim}>{de ? "Mehr über Uncle Jim" : "Learn about Uncle Jim"} <span aria-hidden="true">→</span></a></div>
              <img className={styles.uncleImage} src="/giftbitcoin-generator/uncle-jim-gift.png" alt={de ? "Uncle Jim Wallet als Geschenk mit Schleife" : "Uncle Jim Wallet gift wrapped with a ribbon"} loading="lazy"/>
            </article>
          </div>
        </section>
        <section className={`${styles.section} ${styles.folding}`}>
          <div><h2>{de ? "Ausdrucken und falten" : "Print and fold"}</h2><p className={styles.intro}>{de ? "Aus deiner Vorlage wird ein kleines Geschenk zum Anfassen. Folge der Faltanleitung Schritt für Schritt und sieh dir den fertigen Gutschein an." : "Turn your template into a gift you can hold. Follow the folding guide step by step and see how the finished voucher looks."}</p><a className={styles.textLink} href="https://www.youtube.com/watch?v=DvxvrxqyjB4&t=747s" target="_blank" rel="noopener noreferrer">{de ? "Faltanleitung im Tutorial ansehen" : "Watch the folding tutorial"} ↗</a></div>
          <div className={styles.videoFrame}><video key={foldingVideo} autoPlay muted loop controls playsInline preload="metadata" poster={finishedImage}><source src={foldingVideo} type="video/mp4"/>{de ? "Dein Browser unterstützt dieses Video nicht." : "Your browser does not support this video."}</video><p>{de ? "Den Bogen wenden und auf der weißen Rückseite Kleber auftragen. Wieder umdrehen und die untere Hälfte an der Mittellinie nach hinten falten. Die linke QR-Ecke an der Diagonale umklappen und den linken Teil nach rechts auf die Gutscheinseite falten. Bei Bedarf mit Tesafilm sichern. Der QR-Code im Video ist ein Beispiel." : "Turn the sheet over and apply glue to the white back. Turn it face up and fold the lower half behind along the center line. Fold the left QR corner over the diagonal, then fold the left section to the right onto the voucher face. Secure with tape if desired. The QR code in the video is a sample."}</p></div>
        </section>
        <section className={`${styles.section} ${styles.how}`}>
          <h2>{de ? "So funktioniert der Gutschein" : "How the voucher works"}</h2>
          <p>{de ? "Erstelle zuerst in der Blitz Wallet ein Bitcoin-Geschenk und kopiere den Geschenklink. Alternativ kannst du einen Cashu-Token in einer kompatiblen Wallet, zum Beispiel Cashu.me, erstellen. Wähle dann eine Vorlage und füge den Link oder Token in den Generator ein." : "First create a Bitcoin gift in Blitz Wallet and copy its gift link. Alternatively create a Cashu token in a compatible wallet such as Cashu.me. Then choose a template and paste the link or token into the generator."}</p>
          <p>{de ? "Blitz-Geschenke werden mit Blitz eingelöst. Cashu-Tokens benötigen eine kompatible Cashu-Wallet und vertrauen auf die jeweilige Mint. Das Geschenk ist erst finanziert, wenn du es in deiner Wallet erstellt hast." : "Blitz gifts are claimed in Blitz. Cashu tokens need a compatible Cashu wallet and rely on their mint. The gift is funded only when you create it in your wallet."}</p>
          <a className={styles.button} href={generator}>{de ? "Jetzt Gutschein gestalten" : "Design a voucher"}</a>
        </section>
      </div>
    </main>
  );
}
