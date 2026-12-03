"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import styles from "./gift-offline.module.css";

type Lang = "de" | "en";
type Status = "checking" | "idle" | "working" | "ready" | "unsupported" | "error";

const CACHE_NAME = "gift-voucher-offline-v1";
const PRIME_TIMEOUT_MS = 45000;
const ASSET_BASE = "/giftbitcoin-generator/";
const TEMPLATE_ASSETS = [
  "bitcoin.png",
  "geburtstag.png",
  "weihnachten.png",
  "en/bitcoin.png",
  "en/geburtstag.png",
  "en/weihnachten.png",
  "bitcoin-demo-qr.png",
  "christmas-demo-qr.png",
  "folded-voucher-bitcoin.png",
  "folded-voucher-bitcoin-en.png",
  "folded-voucher-christmas.png",
  "folded-voucher-christmas-en.png",
  "folded-card-face.png",
  "uncle-jim-gift.png",
  "sample-qr.png",
];

function swConfig(locale: Lang) {
  return locale === "de"
    ? { url: "/de/bitcoin-lightning-verschenken/sw.js", scope: "/de/bitcoin-lightning-verschenken/" }
    : { url: "/gift-bitcoin-lightning/sw.js", scope: "/gift-bitcoin-lightning/" };
}

function collectUrls(): string[] {
  const urls = new Set<string>();
  const add = (value: string | null | undefined) => {
    if (!value) return;
    try {
      const url = new URL(value, window.location.href);
      if (url.origin !== window.location.origin) return;
      if (url.protocol !== "https:" && url.protocol !== "http:") return;
      if (url.pathname.startsWith("/api/")) return;
      if (url.searchParams.has("_rsc")) return;
      if (/\.mp4$/i.test(url.pathname)) return;
      urls.add(url.href);
    } catch {
      // Ignore malformed URLs from the DOM or resource timing buffer.
    }
  };

  add(window.location.href.split("#")[0]);
  document.querySelectorAll<HTMLScriptElement>("script[src]").forEach(element => add(element.src));
  document
    .querySelectorAll<HTMLLinkElement>('link[rel="stylesheet"], link[rel="modulepreload"], link[rel="preload"]')
    .forEach(element => add(element.href));
  document.querySelectorAll<HTMLImageElement>("img[src]").forEach(element => add(element.currentSrc || element.src));
  performance.getEntriesByType("resource").forEach(entry => add(entry.name));
  TEMPLATE_ASSETS.forEach(asset => add(`${ASSET_BASE}${asset}`));

  return Array.from(urls);
}

async function cacheHasPage(): Promise<boolean> {
  if (!("caches" in window)) return false;
  try {
    const cache = await caches.open(CACHE_NAME);
    return Boolean(await cache.match(window.location.href.split("#")[0]));
  } catch {
    return false;
  }
}

export default function GeneratorOffline({ locale = "de" }: { locale?: Lang }) {
  const de = locale === "de";
  const [status, setStatus] = useState<Status>("checking");
  const [online, setOnline] = useState(true);
  const [supported, setSupported] = useState(true);
  const busy = useRef(false);

  useEffect(() => {
    const isSupported =
      typeof navigator !== "undefined" &&
      "serviceWorker" in navigator &&
      "caches" in window &&
      window.isSecureContext;
    setSupported(isSupported);
    setOnline(navigator.onLine);

    const updateOnline = () => setOnline(navigator.onLine);
    window.addEventListener("online", updateOnline);
    window.addEventListener("offline", updateOnline);

    if (isSupported) {
      cacheHasPage().then(hasPage => setStatus(hasPage ? "ready" : "idle"));
    } else {
      setStatus("unsupported");
    }

    return () => {
      window.removeEventListener("online", updateOnline);
      window.removeEventListener("offline", updateOnline);
    };
  }, []);

  const makeAvailableOffline = useCallback(async () => {
    if (busy.current || !supported) return;
    busy.current = true;
    setStatus("working");
    const { url, scope } = swConfig(locale);

    try {
      const registration = await navigator.serviceWorker.register(url, { scope });
      await navigator.serviceWorker.ready;

      // Load the lazily split chunks now so their URLs are known and cached.
      await Promise.allSettled([import("qrcode"), import("jspdf")]);

      const urls = collectUrls();
      const worker = registration.active || navigator.serviceWorker.controller;
      let primed = false;

      if (worker) {
        primed = await new Promise<boolean>(resolve => {
          const channel = new MessageChannel();
          const timer = window.setTimeout(() => resolve(false), PRIME_TIMEOUT_MS);
          channel.port1.onmessage = event => {
            window.clearTimeout(timer);
            resolve(event.data?.type === "PRIMED");
          };
          worker.postMessage({ type: "PRIME", urls }, [channel.port2]);
        });
      }

      // The cache is the source of truth; the message can be lost on older browsers.
      let cached = await cacheHasPage();
      for (let attempt = 0; !cached && attempt < 6; attempt++) {
        await new Promise(resolve => window.setTimeout(resolve, 500));
        cached = await cacheHasPage();
      }

      setStatus(cached || primed ? "ready" : "idle");
    } catch {
      setStatus("error");
    } finally {
      busy.current = false;
    }
  }, [locale, supported]);

  const statusText: Record<Status, string> = de
    ? {
        checking: "Status wird geprüft …",
        idle: "Noch nicht offline gespeichert",
        working: "Wird vorbereitet …",
        ready: "Offline bereit",
        unsupported: "Offline-Caching wird nicht unterstützt",
        error: "Offline-Caching ist fehlgeschlagen",
      }
    : {
        checking: "Checking status …",
        idle: "Not available offline yet",
        working: "Preparing …",
        ready: "Offline ready",
        unsupported: "Offline caching is not supported",
        error: "Offline caching failed",
      };

  return (
    <section className={styles.root} aria-labelledby="generator-offline-title">
      <div className={styles.wrap}>
        <div className={styles.card}>
          <div className={styles.header}>
            <h2 id="generator-offline-title">{de ? "Offline & Open Source" : "Offline & open source"}</h2>
            <span className={`${styles.badge} ${styles[status]}`} role="status" aria-live="polite">
              {statusText[status]}
            </span>
          </div>
          <p className={styles.intro}>
            {de
              ? "Dieser Generator rechnet vollständig in deinem Browser. Öffne die Seite einmal online und mache sie offline verfügbar – oder klone den Quellcode und betreibe sie lokal. Ohne Internet verlassen Geschenklinks das Gerät nicht. Das ist sicherer."
              : "This generator runs entirely in your browser. Open the page once while online and make it available offline – or clone the source code and run it locally. Without internet access, gift links never leave your device. That is safer."}
          </p>
          <div className={styles.actions}>
            <button
              type="button"
              className={styles.button}
              onClick={makeAvailableOffline}
              disabled={!supported || status === "working"}
            >
              {de ? "Offline verfügbar machen" : "Make available offline"}
            </button>
            <a
              className={styles.repo}
              href="https://github.com/schnuartz-ai/giftbitcoin-generator"
              target="_blank"
              rel="noopener noreferrer"
            >
              GitHub: giftbitcoin-generator ↗
            </a>
          </div>
          <p className={styles.hint}>
            {online
              ? de
                ? "Der Quellcode ist öffentlich. Du kannst die Seite auch selbst hosten oder lokal öffnen und dann ganz ohne Internet drucken."
                : "The source code is public. You can also host or open the page yourself and then print without any internet connection."
              : de
                ? "Du bist offline. Der Generator funktioniert weiter und sendet keine Geschenklinks."
                : "You are offline. The generator keeps working and sends no gift links."}
          </p>
        </div>
      </div>
    </section>
  );
}
