# Run after capture.py has exported geom.bin and zfar.txt for the requested cameras.
# Example from the workspace root
# & outputs/KeycapPet/library/keyboards/QK60HE/3d/studio/Measure-Depth.ps1 -Cache work/qk-rgb -Views typing,top
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Cache,
    [string[]]$Views = @('typing','top','front','left','rear')
)

$ErrorActionPreference = 'Stop'
$base = (Resolve-Path -LiteralPath $Cache).Path
$folders = foreach ($name in $Views) {
    $folder = Join-Path $base $name
    foreach ($file in @('geom.bin','zfar.txt')) {
        if (-not (Test-Path -LiteralPath (Join-Path $folder $file) -PathType Leaf)) {
            throw "Missing $file in $folder"
        }
    }
    $folder
}

$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$source = Join-Path $PSScriptRoot 'KeyDepth.cs'
$binary = Join-Path $base 'KeyDepth.exe'
& $compiler /nologo /platform:x64 /optimize+ "/out:$binary" $source
if ($LASTEXITCODE -ne 0) { throw "C# build failed ($LASTEXITCODE)" }
& $binary $folders
if ($LASTEXITCODE -ne 0) { throw "Mask rasterization failed ($LASTEXITCODE)" }
