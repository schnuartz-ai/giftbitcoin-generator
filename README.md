# Gift Bitcoin Generator

Ein zweisprachiger Gutschein-Generator für ClavaStack. Wähle eine Druckvorlage oder lade ein eigenes Bild hoch, füge einen oder mehrere Blitz-Geschenklinks oder Cashu-Tokens ein und lade ein druckfertiges A4-PDF herunter oder öffne es direkt zum Drucken. Der Generator erstellt und finanziert keine Geschenke.

Öffentliches Repository: <https://github.com/schnuartz-ai/giftbitcoin-generator>

## Sicherheit und Datenschutz

- **Alles bleibt im Browser.** QR-Codes, Vorschaubilder und PDFs werden lokal per Canvas und `jspdf` erzeugt. Es gibt keinen Server-Endpunkt für Geschenkdaten und keine Übermittlung von Geschenk-IDs, Links oder Tokens an ClavaStack oder Blitz.
- **Kein Blitz-Metadaten-Abruf.** Betrag und Ablauf eines Blitz-Geschenks werden nicht automatisch geladen. Du trägst sie bei Bedarf selbst in die Felder ein. Bei Cashu wird nur der Betrag aus dem Token-Strukturformat gelesen; Signaturen und Einlösestatus werden nicht geprüft.
- **Kein Tracking auf der Generatorseite.** Der Google Tag Manager wird auf `/gift-bitcoin-lightning/generator` und `/de/bitcoin-lightning-verschenken/generator` nicht geladen.
- **Strikte Header.** Die Generatorroute liefert eine restriktive Content-Security-Policy (`default-src 'none'`, `connect-src 'self'`, `frame-ancestors 'none'`), `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Cross-Origin-Resource-Policy: same-origin` und `Cache-Control: no-store`. Die Service-Worker-Dateien haben eine eigene minimale CSP.
- **Eingabegrenzen.** Maximal 20 Geschenklinks, maximal 50.000 Zeichen Gesamt-Payload und 240 Zeichen persönlicher Text. Duplikate werden abgelehnt, weil ein Gutschein nur einmal einlösbar ist. Das Druckfenster wird ohne `document.write` befüllt, sodass keine Eingabe als HTML interpretiert wird.
- **Gift-Links und Tokens sind Inhaberwerte.** Wer sie sieht, kann sie unter Umständen einlösen. Prüfe jeden QR-Code vor dem Verschenken mit der passenden Wallet.

## Offline nutzen

Die Generatorseite lässt sich als Progressive Web App offline verfügbar machen:

1. Seite einmal online öffnen: `/gift-bitcoin-lightning/generator` (Englisch) oder `/de/bitcoin-lightning-verschenken/generator` (Deutsch).
2. Auf **„Offline verfügbar machen“** klicken und warten, bis der Status **„Offline bereit“** zeigt.
3. Netzwerk trennen und die Seite neu laden. Der Generator erzeugt weiterhin QR-Codes und PDFs lokal.

Der Service Worker (`gift-voucher-offline-v1`) speichert ausschließlich statische App-Assets: die Seite, Vorlagen, Poster und die gebauten JS-/CSS-Chunks. Er speichert niemals Nutzereingaben, Geschenklinks, Tokens oder API-Antworten. Beim Klick auf den Button werden die lazy geladenen `qrcode`- und `jspdf`-Chunks vorgeladen und alle same-origin Ressourcen der Seite über `postMessage({type:"PRIME"})` in den Cache gelegt.

Alternativ kannst du den Quellcode klonen und die Seite lokal betreiben:

```powershell
git clone https://github.com/schnuartz-ai/giftbitcoin-generator.git
cd giftbitcoin-generator
# Quellen in einen next-clavastack-Checkout synchronisieren:
./sync-site.ps1 -SiteRoot 'C:/path/to/next-clavastack'
```

Wer die Seite selbst hostet oder lokal öffnet, kann ohne Internet drucken. Ohne Netzwerkverbindung verlassen Geschenklinks das Gerät nicht – das ist sicherer als ein Online-Dienst.

## Ablage und Integration

- `src/`: gehärteter Generator (kein Netzwerkzugriff) und lokale Cashu-Formaterkennung.
- `assets/`: die drei in der [Videobeschreibung](https://www.youtube.com/watch?v=DvxvrxqyjB4) verlinkten Originalvorlagen.
- `assets/en/`: englische Canva-Exporte der drei Vorlagen mit denselben Dateinamen; `sync-site.ps1` kopiert sie in den englischen Asset-Unterordner der Website.
- `website/`: Landingpage, Generator-Route, Offline-Komponente (`GeneratorOffline.tsx`), Service Worker (`sw-en.js`, `sw-de.js`) und der CSP-Header-Helper (`middleware-snippet.ts`). Es gibt keinen API-Proxy mehr.
- `tests/`: Format- und Browserprüfungen mit synthetischen Daten.
- `animation/`: Blender-Szenen und Render-Skripte für die Faltanleitung und die transparenten Vorschaubilder. Der Bogen wird gewendet, auf der weißen Rückseite mit dem Klebestift bestrichen, längs halbiert und an der linken Diagonale und der senkrechten Kante gefaltet. Der sichtbare QR-Code ist ein Demo-Code. `fold.py` und `render-still.py` verwenden Blender-Python (`bpy`) und Pillow, für das Video auch FFmpeg. Mit `GIFT_DESIGN=bitcoin` entsteht die Bitcoin-Version; sonst die Weihnachtsversion. Die Website zeigt vom 1. November bis einschließlich 26. Dezember nach Berliner Zeit das Weihnachtsmotiv, ansonsten das Bitcoin-Motiv.
- `website/integration.patch`: Änderungen an Routing, Sprachwechsel, SEO, Analytics-Schutz und Cloudflare-Routen im Website-Repository.

Die Produktivseite wird im bestehenden `next-clavastack`-Repository gebaut und deployed. Die Landingpage liegt unter `/de/bitcoin-lightning-verschenken`, der Generator darunter unter `/generator`. Die englische Version liegt unter `/gift-bitcoin-lightning` und `/gift-bitcoin-lightning/generator`. Alte englische URLs werden weitergeleitet. `sync-site.ps1` kopiert die Quelldateien, die Offline-Komponente und beide Service Worker in einen angegebenen Next-Checkout. Das Website-Projekt benötigt das Paket `jspdf` (Version 4.2.1 oder kompatibel). Die erforderlichen Cloudflare-Routen in `wrangler.jsonc` müssen dort erhalten bleiben.

```powershell
./sync-site.ps1 -SiteRoot 'C:/path/to/next-clavastack'
node --experimental-strip-types --test tests/gift-data.test.ts
# Bei laufendem Next.js-Server auf Port 3109:
python tests/pdf-browser-check.py
```

## Daten und Grenzen

QR-Erstellung, eigene Bilder, PDF-Erstellung und Cashu-Dekodierung laufen im Browser. Die lange Kante jedes Gutscheins ist im PDF exakt 150 mm (15 cm), was gefaltet etwa 10 cm ergibt. Querformat-Gutscheine werden zu zweit pro A4-Seite angeordnet; Hochformat-Uploads kommen einzeln auf eine Seite. Weitere Gutscheine erhalten zusätzliche Seiten. Bei einem Link wird genau ein Gutschein gedruckt. Eingaben für Betrag und Ablauf gelten für alle Gutscheine; automatisch gelesen wird nur der Cashu-Betrag aus dem Token, alles andere trägst du manuell ein. Duplikate werden abgelehnt, da ein Gutschein nur einmal einlösbar ist. Auf der Generatorseite wird der Google Tag Manager nicht geladen; die aktuellen Anpassungen stehen in `website/integration.patch`. Ein Datumseingabefeld enthält ein Kalendertag, keine Uhrzeit; kontrolliere die genaue Frist in Blitz.

Cashu-Beträge ergeben sich aus den Proofs des Tokens (NUT-00). Die Anzeige prüft weder Signaturen noch den Einlösestatus. Cashu-Tokens haben kein allgemeines Ablaufdatum; eventuell vorhandene Einlösebedingungen müssen separat in der Wallet geprüft werden. Für Blitz wird kein Betrag automatisch angezeigt; trage ihn manuell ein, wenn du ihn kennst. Gift-Links und Tokens sind Inhaberwerte: Wer sie sieht, kann sie unter Umständen einlösen.

Blitz-Geschenke werden mit Blitz eingelöst, Cashu-Tokens mit einer Cashu-kompatiblen Wallet und der zugehörigen Mint. Den QR-Code vor dem Verschenken mit der passenden Wallet testen. Auf den Originalvorlagen wird der QR-Code in der markierten Raute platziert; Position und Größe können angepasst werden.

## Lizenz

MIT – siehe [LICENSE](LICENSE). Copyright (c) 2026 ClavaStack / Finn Schnuartz.

## Quellen

- [Tutorial und Vorlagen](https://www.youtube.com/watch?v=DvxvrxqyjB4)
- [Cashu NUT-00](https://github.com/cashubtc/nuts/blob/main/00.md)
- [Blitz Gifts](https://blitzwalletapp.com/pages/gifts/)
- [Blitz-Website: Gift-Metadaten](https://github.com/BlitzWallet/blitz-website/blob/main/netlify/handle-gift.js)

Die Videobeschreibung und die verknüpfte Canva-Datei enthalten drei Originalvorlagen: Bitcoin, Geburtstag und Weihnachten. Die englischen Vorlagen liegen als separate Canva-Kopie vor. Der Generator bietet in beiden Sprachen diese drei Vorlagen sowie einen eigenen Bild-Upload an.
