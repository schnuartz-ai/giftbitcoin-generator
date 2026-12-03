param([Parameter(Mandatory=$true)][string]$SiteRoot)
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$target = Join-Path $SiteRoot "src/app/[locale]/bitcoin-lightning-verschenken"
$generator = Join-Path $target "generator"
$assets = Join-Path $SiteRoot "public/giftbitcoin-generator"
$swEn = Join-Path $SiteRoot "public/gift-bitcoin-lightning"
$swDe = Join-Path $SiteRoot "public/de/bitcoin-lightning-verschenken"
New-Item -ItemType Directory -Force -Path $target,$generator,$assets,$swEn,$swDe | Out-Null
Copy-Item -LiteralPath (Join-Path $root "src/GiftGenerator.tsx"),(Join-Path $root "src/gift-data.ts"),(Join-Path $root "src/gift.module.css") -Destination $target
Copy-Item -LiteralPath (Join-Path $root "website/Landing.tsx"),(Join-Path $root "website/landing.module.css") -Destination $target
Copy-Item -LiteralPath (Join-Path $root "website/season.ts") -Destination $target
Copy-Item -LiteralPath (Join-Path $root "website/GeneratorFoldingGuide.tsx"),(Join-Path $root "website/GeneratorOffline.tsx"),(Join-Path $root "website/gift-offline.module.css") -Destination $target
Copy-Item -LiteralPath (Join-Path $root "website/landing-page.tsx") -Destination (Join-Path $target "page.tsx")
Copy-Item -LiteralPath (Join-Path $root "website/generator-page.tsx") -Destination (Join-Path $generator "page.tsx")
Copy-Item -LiteralPath (Join-Path $root "website/sw-en.js") -Destination (Join-Path $swEn "sw.js")
Copy-Item -LiteralPath (Join-Path $root "website/sw-de.js") -Destination (Join-Path $swDe "sw.js")
Copy-Item -Path (Join-Path $root "assets/*.png"),(Join-Path $root "assets/*.webp"),(Join-Path $root "assets/*.mp4") -Destination $assets
$englishAssets = Join-Path $root "assets/en"
if (Test-Path -LiteralPath $englishAssets) {
  $englishTarget = Join-Path $assets "en"
  New-Item -ItemType Directory -Force -Path $englishTarget | Out-Null
  Copy-Item -Path (Join-Path $englishAssets "*.png") -Destination $englishTarget
}
# The former Blitz metadata proxy is gone: the generator never contacts a server.
$staleApi = Join-Path $SiteRoot "src/app/api/giftbitcoin"
if (Test-Path -LiteralPath $staleApi) {
  Remove-Item -LiteralPath $staleApi -Recurse -Force
}
Write-Output "Quellen kopiert. CSP-Header aus website/middleware-snippet.ts und die SW-Header aus next.config.mjs separat prüfen."
