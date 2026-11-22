param([Parameter(Mandatory=$true)][string]$SiteRoot)
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$target = Join-Path $SiteRoot "src/app/[locale]/bitcoin-lightning-verschenken"
$generator = Join-Path $target "generator"
$api = Join-Path $SiteRoot "src/app/api/giftbitcoin"
$assets = Join-Path $SiteRoot "public/giftbitcoin-generator"
New-Item -ItemType Directory -Force -Path $target,$generator,$api,$assets | Out-Null
Copy-Item -LiteralPath (Join-Path $root "src/GiftGenerator.tsx"),(Join-Path $root "src/gift-data.ts"),(Join-Path $root "src/gift.module.css") -Destination $target
Copy-Item -LiteralPath (Join-Path $root "website/Landing.tsx"),(Join-Path $root "website/landing.module.css") -Destination $target
Copy-Item -LiteralPath (Join-Path $root "website/season.ts") -Destination $target
Copy-Item -LiteralPath (Join-Path $root "website/GeneratorFoldingGuide.tsx") -Destination $target
Copy-Item -LiteralPath (Join-Path $root "website/landing-page.tsx") -Destination (Join-Path $target "page.tsx")
Copy-Item -LiteralPath (Join-Path $root "website/generator-page.tsx") -Destination (Join-Path $generator "page.tsx")
Copy-Item -LiteralPath (Join-Path $root "website/api-route.ts") -Destination (Join-Path $api "route.ts")
Copy-Item -Path (Join-Path $root "assets/*.png"),(Join-Path $root "assets/*.webp"),(Join-Path $root "assets/*.mp4") -Destination $assets
$englishAssets = Join-Path $root "assets/en"
if (Test-Path -LiteralPath $englishAssets) {
  $englishTarget = Join-Path $assets "en"
  New-Item -ItemType Directory -Force -Path $englishTarget | Out-Null
  Copy-Item -Path (Join-Path $englishAssets "*.png") -Destination $englishTarget
}
Write-Output "Quellen kopiert. Routing und Analytics-Schutz aus website/integration.patch separat prüfen."
