# Gift Bitcoin Generator

Ein zweisprachiger Gutschein-Generator für ClavaStack. Wähle eine Druckvorlage oder lade ein eigenes Bild hoch, füge einen Blitz-Geschenklink oder Cashu-Token ein und lade das fertige Bild als PNG herunter. Der Generator erstellt und finanziert keine Geschenke.

## Ablage und Integration

- `src/`: Generator und lokale Cashu-Formaterkennung.
- `assets/`: die drei in der [Videobeschreibung](https://www.youtube.com/watch?v=DvxvrxqyjB4) verlinkten Originalvorlagen.
- `website/`: Landingpage und Next.js-Routen inklusive Blitz-Metadaten-Proxy.
- `tests/`: Format- und Browserprüfungen mit synthetischen Daten.
- `animation/`: Blender-Szene und Erzeugungsskript für die erste Falte; das Anleitungsvideo verbindet diese Animation mit einem beschleunigten Ausschnitt des eigenen Tutorials. Das Foto des gefalteten Gutscheins stammt ebenfalls aus dem Tutorial.
- `website/integration.patch`: Änderungen an Routing, Sprachwechsel, SEO, Analytics-Schutz und Cloudflare-Routen im Website-Repository.

Die Produktivseite wird im bestehenden `next-clavastack`-Repository gebaut und deployed. Die Landingpage liegt unter `/de/bitcoin-lightning-verschenken`, der Generator darunter unter `/generator`. Die englische Version liegt unter `/gift-bitcoin-lightning` und `/gift-bitcoin-lightning/generator`. Alte englische URLs werden weitergeleitet. `sync-site.ps1` kopiert die Quelldateien und Bilder in einen angegebenen Next-Checkout. Die zwei für das Cloudflare-Routing notwendigen Einträge in `wrangler.jsonc` müssen dort erhalten bleiben.

```powershell
./sync-site.ps1 -SiteRoot 'C:/path/to/next-clavastack'
node --experimental-strip-types --test tests/gift-data.test.ts
```

## Daten und Grenzen

QR-Erstellung, eigene Bilder und Cashu-Dekodierung laufen im Browser. Bei einem erkannten Blitz-Link wird ausschließlich die Geschenk-UUID an den ClavaStack-Endpunkt und von dort an Blitz übermittelt, um Betrag und Ablauf abzurufen. Der geheime Fragment-Schlüssel wird nicht versendet. Auf der Generatorseite wird der Google Tag Manager nicht geladen; die zugehörige Anpassung steht in `website/analytics.patch`. Ist der Abruf nicht möglich, können die Angaben aus der Wallet manuell eingetragen werden. Ein Datumseingabefeld enthält ein Kalendertag, keine Uhrzeit; kontrolliere die genaue Frist in Blitz.

Cashu-Beträge ergeben sich aus den Proofs des Tokens (NUT-00). Die Anzeige prüft weder Signaturen noch den Einlösestatus. Cashu-Tokens haben kein allgemeines Ablaufdatum; eventuell vorhandene Einlösebedingungen müssen separat in der Wallet geprüft werden. Für Blitz wird nur ein Betrag in BTC/Sats automatisch angezeigt, nicht der Betrag von USD-Geschenken. Gift-Links und Tokens sind Inhaberwerte: Wer sie sieht, kann sie unter Umständen einlösen.

Blitz-Geschenke werden mit Blitz eingelöst, Cashu-Tokens mit einer Cashu-kompatiblen Wallet und der zugehörigen Mint. Den QR-Code vor dem Verschenken mit der passenden Wallet testen. Auf den Originalvorlagen wird der QR-Code in der markierten Raute platziert; Position und Größe können angepasst werden.

## Quellen

- [Tutorial und Vorlagen](https://www.youtube.com/watch?v=DvxvrxqyjB4)
- [Cashu NUT-00](https://github.com/cashubtc/nuts/blob/main/00.md)
- [Blitz Gifts](https://blitzwalletapp.com/pages/gifts/)
- [Blitz-Website: Gift-Metadaten](https://github.com/BlitzWallet/blitz-website/blob/main/netlify/handle-gift.js)

Im Tutorial sind drei Bildvorlagen direkt verlinkt. Eine vierte Vorlage ist noch nicht identifiziert; zusätzlich ist ein eigener Bild-Upload verfügbar.
