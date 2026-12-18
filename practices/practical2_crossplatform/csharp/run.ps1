$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Dll = Join-Path $Root 'build\native.dll'
if (-not (Test-Path $Dll)) {
    throw 'Build native.dll first using make native CC=gcc in UCRT64.'
}
if (-not ('NativeDemo' -as [type])) {
    Add-Type -Path (Join-Path $PSScriptRoot 'NativeDemo.cs')
}
[NativeDemo]::Run($Dll)
