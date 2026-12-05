[CmdletBinding()]
param([switch]$Offline, [switch]$Repair, [string]$ArchiveCache, [string]$App)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$installer = Join-Path $root 'third-party/jianying-draft-collab/install.ps1'
$settings = @{
    RuntimeRoot = (Join-Path $root '.local/runtime')
    SkillRoot = (Join-Path $root '.local/upstream-skill/jianying-draft-collab')
    Offline = $Offline
    Repair = $Repair
}
if ($ArchiveCache) { $settings.ArchiveCache = $ArchiveCache }
$PSNativeCommandUseErrorActionPreference = $false
$previous = $env:JY_APP_OVERRIDE
try {
    if ($App) { $env:JY_APP_OVERRIDE = $App }
    & $installer @settings
    $code = $LASTEXITCODE
} finally {
    $env:JY_APP_OVERRIDE = $previous
}
exit $code
