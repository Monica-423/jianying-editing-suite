[CmdletBinding()]
param(
    [string]$RuntimeRoot,
    [string]$App,
    [Parameter(ValueFromRemainingArguments=$true)][string[]]$SuiteArgs
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (-not $RuntimeRoot) { $RuntimeRoot = Join-Path $root '.local/runtime' }
$runtime = (Resolve-Path -LiteralPath $RuntimeRoot).Path
$runtimeConfig = Get-Content -Raw -Encoding utf8 -LiteralPath (Join-Path $runtime 'runtime-config.json') | ConvertFrom-Json
$exe = $runtimeConfig.core.python
if (-not [IO.Path]::IsPathRooted($exe)) { $exe = Join-Path $runtime $exe }
$previous = $env:VOLC_AGENT_API_KEY
$previousArk = $env:ARK_API_KEY
$previousBytecode = $env:PYTHONDONTWRITEBYTECODE
try {
    if ([string]::IsNullOrWhiteSpace($previous)) {
        $env:VOLC_AGENT_API_KEY = [Environment]::GetEnvironmentVariable('VOLC_AGENT_API_KEY', 'User')
    }
    if ([string]::IsNullOrWhiteSpace($previousArk)) {
        $env:ARK_API_KEY = [Environment]::GetEnvironmentVariable('ARK_API_KEY', 'User')
    }
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $appArgs = @()
    if ($App) { $appArgs = @('--app', $App) }
    & $exe -X utf8 (Join-Path $root 'src/suite.py') --runtime $runtime @appArgs @SuiteArgs
    $exitCode = $LASTEXITCODE
} finally {
    $env:VOLC_AGENT_API_KEY = $previous
    $env:ARK_API_KEY = $previousArk
    $env:PYTHONDONTWRITEBYTECODE = $previousBytecode
}
exit $exitCode
