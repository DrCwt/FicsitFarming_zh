<#
  Rebuild FicsitFarming_zh.pak from the original mod pak + translations/FicsitFarming.tsv.

  Example:
    .\tools\build.ps1 `
        -SourcePak "D:\Steam\steamapps\common\Satisfactory\FactoryGame\Mods\GameFeatures\FicsitFarming\Content\Paks\Windows\FicsitFarmingFactoryGame-Windows.pak" `
        -Repak     "E:\tools\repak\repak.exe" `
        -OodleDir  "E:\tools\repak"
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$SourcePak,
    [Parameter(Mandatory)][string]$Repak,
    [string]$OodleDir,
    [string]$OutDir = (Join-Path $PSScriptRoot '..\build'),
    [string]$Tsv    = (Join-Path $PSScriptRoot '..\translations\FicsitFarming.tsv'),
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$OutDir = [IO.Path]::GetFullPath($OutDir)
$root   = Split-Path $PSScriptRoot -Parent

if ($OodleDir) { $env:PATH = "$OodleDir;$env:PATH" }

# 目标 pak 的挂载点/seed 必须与本包一致，这里从原 pak 元信息里读
$mountPoint = '../../../FactoryGame/Mods/GameFeatures/FicsitFarming/'
$seedDec    = 2901984855          # 0xACF8C657

Write-Host "[1/5] unpack $SourcePak"
$ex = Join-Path $OutDir 'extract'
if (Test-Path $ex) { Remove-Item $ex -Recurse -Force }
& $Repak unpack -o $ex $SourcePak
if ($LASTEXITCODE) { throw "repak unpack failed ($LASTEXITCODE)" }

$enLocres = Join-Path $ex 'Content\Localization\FicsitFarming\en\FicsitFarming.locres'
if (-not (Test-Path $enLocres)) { throw "en locres not found: $enLocres" }

Write-Host "[2/5] build zh-Hans locres"
$zhLocres = Join-Path $OutDir 'FicsitFarming\zh-Hans.locres'
& $Python (Join-Path $root 'tools\build_locres.py') $enLocres (Resolve-Path $Tsv) $zhLocres
if ($LASTEXITCODE) { throw "build_locres failed ($LASTEXITCODE)" }

Write-Host "[3/5] stage pak payload"
$stage = Join-Path $OutDir 'pak'
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
$target = Join-Path $stage 'Content\Localization\FicsitFarming\zh-Hans'
New-Item -ItemType Directory -Force $target | Out-Null
Copy-Item $zhLocres (Join-Path $target 'FicsitFarming.locres')

Write-Host "[4/5] pack"
$pakOut = Join-Path $OutDir 'FicsitFarming_zhFactoryGame-Windows_P.pak'
& $Repak pack --version V11 --mount-point $mountPoint --path-hash-seed $seedDec --compression Oodle $stage $pakOut
if ($LASTEXITCODE) { throw "repak pack failed ($LASTEXITCODE)" }

Write-Host "[5/5] verify"
& $Repak info $pakOut
& $Repak list $pakOut
Write-Host "OK -> $pakOut"
