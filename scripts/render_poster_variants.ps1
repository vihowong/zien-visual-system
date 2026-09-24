# ZIEN visual system - render one poster in all three ground variants.
#
# Usage:
#   pwsh -File render_poster_variants.ps1 -Html "poster.html"
#   pwsh -File render_poster_variants.ps1 -Html "poster.html" -OutDir ".\out" -W 1080 -H 1440 -Scale 1
#
# How it works: the root <div class="poster"> is rewritten to class="poster",
# "poster dark" and "poster alert". The three temporary copies live in the system
# temp folder and carry a <base href="..."> pointing back at the source folder,
# so relative logo/font paths still resolve and no scratch files are left in the
# project directory. Output files get -dark / -alert suffixes.
#
# ASCII-only on purpose: Windows PowerShell 5.1 reads BOM-less .ps1 files as ANSI.
param(
  [Parameter(Mandatory = $true)][string]$Html,
  [string]$OutDir = '',
  [int]$W = 1080,
  [int]$H = 1920,
  [int]$Scale = 2,
  [string]$Renderer = (Join-Path $PSScriptRoot 'render_poster.js')
)

$ErrorActionPreference = 'Stop'
$utf8 = [System.Text.UTF8Encoding]::new($false)

$src = (Resolve-Path -LiteralPath $Html).Path
$dir = Split-Path -Parent $src
$name = [System.IO.Path]::GetFileNameWithoutExtension($src)
if (-not $OutDir) { $OutDir = $dir }
if (-not (Test-Path -LiteralPath $OutDir)) { New-Item -ItemType Directory -Path $OutDir | Out-Null }
$OutDir = (Resolve-Path -LiteralPath $OutDir).Path

$raw = [System.IO.File]::ReadAllText($src, $utf8)
if ($raw -notmatch '<div class="poster') {
  throw 'Root element <div class="poster"> not found - the three-ground switch depends on it.'
}

# Normalise first (a file already set to dark/alert goes back to default), then emit each variant.
$base = $raw -replace 'class="poster(\s+(dark|alert))?"', 'class="poster"'
$baseUri = 'file:///' + ($dir -replace '\\', '/') + '/'
$base = $base -replace '<head>', ("<head>`n" + '<base href="' + $baseUri + '">')

$tmp = Join-Path $env:TEMP ('zien-variants-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $tmp | Out-Null

$variants = @(
  @{ label = 'light (default)';    cls = 'poster';       suffix = '' },
  @{ label = 'dark';               cls = 'poster dark';  suffix = '-dark' },
  @{ label = 'alert (full yellow)'; cls = 'poster alert'; suffix = '-alert' }
)

foreach ($v in $variants) {
  $html = if ($v.cls -eq 'poster') { $base } else { $base -replace 'class="poster"', ('class="' + $v.cls + '"') }
  $tmpHtml = Join-Path $tmp ($name + $v.suffix + '.html')
  [System.IO.File]::WriteAllText($tmpHtml, $html, $utf8)

  $out = Join-Path $OutDir ($name + $v.suffix + '.png')
  & node $Renderer ('--html=' + $tmpHtml) ('--out=' + $out) ('--w=' + $W) ('--h=' + $H) ('--scale=' + $Scale) | Out-Null
  "{0,-22} -> {1}" -f $v.label, $out
}
