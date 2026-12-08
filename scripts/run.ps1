[CmdletBinding()]
param(
    [string]$RuntimeRoot,
    [string]$App,
    [string]$Workspace,
    [ValidateSet('suite', 'video', 'voice', 'music', 'draft', 'env')][string]$Tool = 'suite',
    [Parameter(ValueFromRemainingArguments=$true)][string[]]$SuiteArgs
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$workspaceRoot = if ($Workspace) { (Resolve-Path -LiteralPath $Workspace).Path } else { $root }
if (-not $RuntimeRoot) { $RuntimeRoot = Join-Path $workspaceRoot '.local/runtime' }
$runtime = (Resolve-Path -LiteralPath $RuntimeRoot).Path
$runtimeConfig = Get-Content -Raw -Encoding utf8 -LiteralPath (Join-Path $runtime 'runtime-config.json') | ConvertFrom-Json
$exe = $runtimeConfig.core.python
if (-not [IO.Path]::IsPathRooted($exe)) { $exe = Join-Path $runtime $exe }
$previous = $env:VOLC_AGENT_API_KEY
$previousArk = $env:ARK_API_KEY
$previousBytecode = $env:PYTHONDONTWRITEBYTECODE
$previousApp = $env:JY_APP_OVERRIDE
$previousPath = $env:PATH
try {
    if ([string]::IsNullOrWhiteSpace($previous)) {
        $env:VOLC_AGENT_API_KEY = [Environment]::GetEnvironmentVariable('VOLC_AGENT_API_KEY', 'User')
    }
    if ([string]::IsNullOrWhiteSpace($previousArk)) {
        $env:ARK_API_KEY = [Environment]::GetEnvironmentVariable('ARK_API_KEY', 'User')
    }
    $env:PYTHONDONTWRITEBYTECODE = '1'
    if ($Tool -eq 'suite') {
        $appArgs = @()
        if ($App) { $appArgs = @('--app', $App) }
        & $exe -X utf8 (Join-Path $root 'src/suite.py') --runtime $runtime --workspace $workspaceRoot @appArgs @SuiteArgs
    } elseif ($Tool -eq 'voice') {
        $media = $runtimeConfig.media.ffmpeg
        if (-not [IO.Path]::IsPathRooted($media)) { $media = Join-Path $runtime $media }
        $env:PATH = (Split-Path -Parent $media) + [IO.Path]::PathSeparator + $previousPath
        & $exe -X utf8 (Join-Path $runtime 'scripts/pipeline.py') @SuiteArgs
    } else {
        if ($App) { $env:JY_APP_OVERRIDE = $App }
        & (Join-Path $runtime 'run.ps1') $Tool @SuiteArgs
    }
    $exitCode = $LASTEXITCODE
} finally {
    $env:VOLC_AGENT_API_KEY = $previous
    $env:ARK_API_KEY = $previousArk
    $env:PYTHONDONTWRITEBYTECODE = $previousBytecode
    $env:JY_APP_OVERRIDE = $previousApp
    $env:PATH = $previousPath
}
exit $exitCode
