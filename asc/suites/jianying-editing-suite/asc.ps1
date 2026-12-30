# Runs with Windows PowerShell 5.1 and PowerShell 7.
$ascArguments = $args
$ErrorActionPreference = 'Stop'

function Find-AscTool($Name, $Override, $Installed, $VersionPattern) {
    $Candidates = @()
    if ($Override) {
        $Candidates += $Override
    } else {
        $Candidates += $Installed
        foreach ($Folder in ($env:Path -split ';')) {
            $Folder = $Folder.Trim().Trim('"')
            if ($Folder -match '^(?:[a-zA-Z]:[\\/]|\\\\)') {
                $Candidates += [IO.Path]::Combine($Folder, $Name)
            }
        }
    }

    $Rejected = @()
    foreach ($Candidate in ($Candidates | Select-Object -Unique)) {
        if ($Candidate -notmatch '^(?:[a-zA-Z]:[\\/]|\\\\)') {
            if ($Override) { $Rejected += "$Candidate (expected an absolute path)" }
            continue
        }
        if (-not (Test-Path -LiteralPath $Candidate -PathType Leaf)) {
            if ($Override) { $Rejected += "$Candidate (executable file not found)" }
            continue
        }
        try {
            $Version = & $Candidate --version 2>&1
            $VersionText = "$Version".Trim()
            if ($LASTEXITCODE -eq 0 -and $VersionText -match $VersionPattern) {
                return [IO.Path]::GetFullPath($Candidate)
            }
            $Rejected += "$Candidate ($VersionText)"
        } catch {
            $Rejected += "$Candidate ($($_.Exception.Message))"
        }
    }

    $Details = if ($Rejected.Count) { " Rejected: $($Rejected -join '; ')" } else { '' }
    throw "No compatible $Name found.$Details"
}

$OriginalGit = $env:ASC_GIT
try {
    $NodeCandidates = @()
    $GitCandidates = @()
    foreach ($Folder in @($env:ProgramW6432, $env:ProgramFiles, $env:LOCALAPPDATA) | Where-Object { $_ }) {
        $NodeCandidates += [IO.Path]::Combine($Folder, 'nodejs\node.exe')
        $GitCandidates += [IO.Path]::Combine($Folder, 'Git\cmd\git.exe')
    }
    if ($env:LOCALAPPDATA) {
        $GitCandidates += [IO.Path]::Combine($env:LOCALAPPDATA, 'Programs\Git\cmd\git.exe')
    }
    # Match the version emitted by Node and require the minimum major from package.json.
    $Node = Find-AscTool 'node.exe' $env:ASC_NODE $NodeCandidates '^v(?:2[4-9]|[3-9][0-9]|[1-9][0-9]{2,})\.\d+\.\d+$'
    $env:ASC_GIT = Find-AscTool 'git.exe' $OriginalGit $GitCandidates '^git version \d+\.\d+'
    & $Node (Join-Path $PSScriptRoot 'asc.mjs') @ascArguments
    $AscExit = $LASTEXITCODE
} catch {
    $AscExit = 1
    [Console]::Error.WriteLine($_.Exception.Message + ' ASC requires Node.js 24+ and Git. Set ASC_NODE or ASC_GIT to an absolute executable path to override discovery.')
} finally {
    $env:ASC_GIT = $OriginalGit
}
exit $AscExit
