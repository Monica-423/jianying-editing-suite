# Quick Install and Acceptance Checklist

[简体中文](INSTALL_PROMPT.md)

Use this page to ask an AI agent to install the Jianying Editing Skills Suite on Windows 11 x64. Required tools are Jianying Pro, PowerShell 7, Python 3.11+, and Git. Use a short writable path such as `D:\JES`, and keep the product source repository separate from the deployment workspace.

## Copy-ready setup request

> Fetch the Jianying Editing Skills Suite from https://github.com/Monica-423/jianying-editing-suite. Follow INSTALL_PROMPT.en.md to stage and install it in a separate deployment workspace. Run the tool checks, native Jianying probe, and synthetic acceptance workflow. Import the test draft into Jianying Pro and confirm it appears on the home screen, opens, and plays. Report each result and any missing setup.

## 1. Get the product source

For a Git deployment, set the repository and deployment paths separately:

```powershell
$root = 'D:\JES'
$repo = Join-Path $root 'repo'
$deploy = Join-Path $root 'app'
New-Item -ItemType Directory -Path $root -Force | Out-Null
git clone https://github.com/Monica-423/jianying-editing-suite.git $repo
if ($LASTEXITCODE -ne 0) { throw 'Source checkout failed' }
Set-Location -LiteralPath $repo
```

For a GitHub Release source ZIP, download both the ZIP and `SHA256SUMS.txt`, verify the archive with `Get-FileHash -Algorithm SHA256`, and extract it. In ZIP mode, use the extracted root as both `$source` and `$deploy` for the steps below.

## 2. Stage the source and install the runtime

```powershell
$stage = python -B .\scripts\deploy.py --workspace $deploy stage --ref main | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Source staging failed' }
$source = $stage.source
& (Join-Path $source 'scripts/setup.ps1') -Workspace $deploy
if ($LASTEXITCODE -ne 0) { throw 'Runtime setup failed' }
$run = Join-Path $source 'scripts/run.ps1'
```

For an offline cache, add `-Offline -ArchiveCache <directory>` to `setup.ps1`. For a custom Jianying installation, pass `-App <directory>` to setup and run commands.

## 3. Check the environment and create a synthetic draft

```powershell
$check = Join-Path $deploy ('private/check-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
$acceptance = Join-Path $check 'acceptance'
New-Item -ItemType Directory -Path $check -Force | Out-Null
& $run -Workspace $deploy -SuiteArgs @('doctor')
if ($LASTEXITCODE -ne 0) { throw 'Environment check failed' }
& $run -Workspace $deploy -Tool draft -SuiteArgs @(
  'probe', '--required', 'read', 'create', '--output', (Join-Path $check 'native')
)
if ($LASTEXITCODE -ne 0) { throw 'Native Jianying probe failed' }
& $run -Workspace $deploy -SuiteArgs @('acceptance', $acceptance)
if ($LASTEXITCODE -ne 0) { throw 'Synthetic acceptance failed' }
```

Confirm the acceptance output includes a decodable `preview.mp4` and a draft that passed native readback.

## 4. Import and inspect the draft

Close Jianying Pro before updating its local draft index. Package and import the synthetic draft, then reopen Jianying Pro and confirm that the draft appears, opens, and plays through:

```powershell
$zip = Join-Path $check 'Jianying-draft.zip'
& $run -Workspace $deploy -SuiteArgs @('pack', (Join-Path $acceptance 'draft'), $zip)
if ($LASTEXITCODE -ne 0) { throw 'Draft packaging failed' }
& $run -Workspace $deploy -SuiteArgs @('import-draft', $zip, '--name', 'JES Install Acceptance')
if ($LASTEXITCODE -ne 0) { throw 'Draft import failed' }
```

Verify the import receipt reports successful registration and native readback. Record home-screen visibility and playback separately from automated checks.

## 5. Activate and check the skills

```powershell
python -B .\scripts\deploy.py --workspace $deploy activate $stage.commit
if ($LASTEXITCODE -ne 0) { throw 'Skill activation failed' }
python -B .\scripts\deploy.py --workspace $deploy status
if ($LASTEXITCODE -ne 0) { throw 'Skill status check failed' }
```

Activation links the nine product skills into the common `~/.agents/skills/` directory and detects supported installed client directories. Use repeated `--client` or `--skill` options to select a subset. If the current agent has not refreshed skill discovery, read `skills/<name>/SKILL.md` from the staged source directly.

## Optional cloud features

Set `VOLC_AGENT_API_KEY` in `$deploy\.local\runtime\.env` to enable cloud video understanding, speech recognition, and voice generation. Offline editing, draft packaging, and restoration do not require that key.

The product's ASC snapshots are source-distribution files. To update registered ASC suites, work in the registered ASC workspace and follow [ASC maintenance](docs/ASC_MAINTENANCE.en.md).
