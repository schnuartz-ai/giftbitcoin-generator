# Gift Bitcoin Generator

Ein zweisprachiger Gutschein-Generator für ClavaStack. Wähle eine Druckvorlage oder lade ein eigenes Bild hoch, füge einen oder mehrere Blitz-Geschenklinks oder Cashu-Tokens ein und lade ein druckfertiges A4-PDF herunter oder öffne es direkt zum Drucken. Der Generator erstellt und finanziert keine Geschenke.

## Ablage und Integration

- `src/`: Generator und lokale Cashu-Formaterkennung.
- `assets/`: die drei in der [Videobeschreibung](https://www.youtube.com/watch?v=DvxvrxqyjB4) verlinkten Originalvorlagen.
- `assets/en/`: englische Canva-Exporte der drei Vorlagen mit denselben Dateinamen; `sync-site.ps1` kopiert sie in den englischen Asset-Unterordner der Website.
- `website/`: Landingpage und Next.js-Routen inklusive Blitz-Metadaten-Proxy.
- `tests/`: Format- und Browserprüfungen mit synthetischen Daten.
- `animation/`: Blender-Szenen und Render-Skripte für die Faltanleitung und die transparenten Vorschaubilder. Der Bogen wird gewendet, auf der weißen Rückseite mit dem Klebestift bestrichen, längs halbiert und an der linken Diagonale und der senkrechten Kante gefaltet. Der sichtbare QR-Code ist ein Demo-Code. `fold.py` und `render-still.py` verwenden Blender-Python (`bpy`) und Pillow, für das Video auch FFmpeg. Mit `GIFT_DESIGN=bitcoin` entsteht die Bitcoin-Version; sonst die Weihnachtsversion. Die Website zeigt vom 1. November bis einschließlich 26. Dezember nach Berliner Zeit das Weihnachtsmotiv, ansonsten das Bitcoin-Motiv.
- `website/integration.patch`: Änderungen an Routing, Sprachwechsel, SEO, Analytics-Schutz und Cloudflare-Routen im Website-Repository.

Die Produktivseite wird im bestehenden `next-clavastack`-Repository gebaut und deployed. Die Landingpage liegt unter `/de/bitcoin-lightning-verschenken`, der Generator darunter unter `/generator`. Die englische Version liegt unter `/gift-bitcoin-lightning` und `/gift-bitcoin-lightning/generator`. Alte englische URLs werden weitergeleitet. `sync-site.ps1` kopiert die Quelldateien und Bilder in einen angegebenen Next-Checkout. Das Website-Projekt benötigt das Paket `jspdf` (Version 4.2.1 oder kompatibel). Die erforderlichen Cloudflare-Routen in `wrangler.jsonc` müssen dort erhalten bleiben.

```powershell
./sync-site.ps1 -SiteRoot 'C:/path/to/next-clavastack'
node --experimental-strip-types --test tests/gift-data.test.ts
# Bei laufendem Next.js-Server auf Port 3109:
python tests/pdf-browser-check.py
```

## Daten und Grenzen

QR-Erstellung, eigene Bilder, PDF-Erstellung und Cashu-Dekodierung laufen im Browser. Die lange Kante jedes Gutscheins ist im PDF exakt 150 mm (15 cm), was gefaltet etwa 10 cm ergibt. Querformat-Gutscheine werden zu zweit pro A4-Seite angeordnet; Hochformat-Uploads kommen einzeln auf eine Seite. Weitere Gutscheine erhalten zusätzliche Seiten. Bei einem Link wird genau ein Gutschein gedruckt. Eingaben für Betrag und Ablauf gelten als gemeinsamer Ersatz, wenn die jeweiligen Werte nicht automatisch erkannt werden. Duplikate werden abgelehnt, da ein Gutschein nur einmal einlösbar ist. Bei einem erkannten Blitz-Link wird ausschließlich die Geschenk-UUID an den ClavaStack-Endpunkt und von dort an Blitz übermittelt, um Betrag und Ablauf abzurufen. Der geheime Fragment-Schlüssel wird nicht versendet. Auf der Generatorseite wird der Google Tag Manager nicht geladen; die aktuellen Anpassungen stehen in `website/integration.patch`. Ist der Abruf nicht möglich, können die Angaben aus der Wallet manuell eingetragen werden. Ein Datumseingabefeld enthält ein Kalendertag, keine Uhrzeit; kontrolliere die genaue Frist in Blitz.

Cashu-Beträge ergeben sich aus den Proofs des Tokens (NUT-00). Die Anzeige prüft weder Signaturen noch den Einlösestatus. Cashu-Tokens haben kein allgemeines Ablaufdatum; eventuell vorhandene Einlösebedingungen müssen separat in der Wallet geprüft werden. Für Blitz wird nur ein Betrag in BTC/Sats automatisch angezeigt, nicht der Betrag von USD-Geschenken. Gift-Links und Tokens sind Inhaberwerte: Wer sie sieht, kann sie unter Umständen einlösen.

Blitz-Geschenke werden mit Blitz eingelöst, Cashu-Tokens mit einer Cashu-kompatiblen Wallet und der zugehörigen Mint. Den QR-Code vor dem Verschenken mit der passenden Wallet testen. Auf den Originalvorlagen wird der QR-Code in der markierten Raute platziert; Position und Größe können angepasst werden.

## Quellen

- [Tutorial und Vorlagen](https://www.youtube.com/watch?v=DvxvrxqyjB4)
- [Cashu NUT-00](https://github.com/cashubtc/nuts/blob/main/00.md)
- [Blitz Gifts](https://blitzwalletapp.com/pages/gifts/)
- [Blitz-Website: Gift-Metadaten](https://github.com/BlitzWallet/blitz-website/blob/main/netlify/handle-gift.js)

Die Videobeschreibung und die verknüpfte Canva-Datei enthalten drei Originalvorlagen: Bitcoin, Geburtstag und Weihnachten. Die englischen Vorlagen liegen als separate Canva-Kopie vor. Der Generator bietet in beiden Sprachen diese drei Vorlagen sowie einen eigenen Bild-Upload an.
