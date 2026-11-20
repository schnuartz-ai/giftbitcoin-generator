"use client";

import { useEffect, useState } from "react";
import { isChristmasSeason } from "./season";
import styles from "./landing.module.css";

export default function GeneratorFoldingGuide({ locale }: { locale: string }) {
  const de = locale === "de";
  const [christmas, setChristmas] = useState(false);

  useEffect(() => {
    const updateSeason = () => setChristmas(isChristmasSeason(new Date()));
    updateSeason();
    const timer = window.setInterval(updateSeason, 15 * 60 * 1000);
    document.addEventListener("visibilitychange", updateSeason);
    return () => {
      window.clearInterval(timer);
      document.removeEventListener("visibilitychange", updateSeason);
    };
  }, []);

  const video = christmas ? "folding-guide.mp4?v=blender-fold-2" : "folding-guide-bitcoin.mp4";
  const poster = christmas ? "folded-voucher-christmas.png" : "folded-voucher-bitcoin.png";

  return (
    <section className={styles.root} aria-labelledby="generator-folding-title">
      <div className={styles.wrap}>
        <div className={`${styles.section} ${styles.folding}`}>
          <div>
            <h2 id="generator-folding-title">{de ? "So faltest du deinen Gutschein" : "How to fold your voucher"}</h2>
            <p className={styles.intro}>{de ? "Drucke deinen Gutschein aus und folge der Faltanleitung im Video." : "Print your voucher and follow the folding steps in the video."}</p>
          </div>
          <div className={styles.videoFrame}>
            <video key={video} autoPlay muted loop controls playsInline preload="metadata" poster={`/giftbitcoin-generator/${poster}`} aria-label={de ? "Animation: Bitcoin-Gutschein falten" : "Animation: folding a Bitcoin voucher"}>
              <source src={`/giftbitcoin-generator/${video}`} type="video/mp4" />
              {de ? "Dein Browser unterstützt dieses Video nicht." : "Your browser does not support this video."}
            </video>
            <p>{de ? "Den Bogen wenden und die weiße Rückseite mit Kleber bestreichen. Wieder umdrehen, die untere Hälfte nach hinten falten, die QR-Ecke diagonal umklappen und den linken Teil nach rechts falten. Bei Bedarf mit Tesafilm sichern. Der QR-Code im Video ist ein Beispiel." : "Turn the sheet over and apply glue to the white back. Turn it face up, fold the lower half behind, fold the QR corner along the diagonal, and fold the left section to the right. Secure with tape if desired. The QR code in the video is a sample."}</p>
          </div>
        </div>
      </div>
    </section>
  );
}
