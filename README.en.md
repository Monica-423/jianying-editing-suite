# Jianying Editing Skills Suite

[简体中文](README.md)

A Windows 11 x64 suite of nine Agent Skills for Jianying Pro. It prepares and analyzes source media, assembles voice-over, captions, and music, builds editable Jianying drafts, registers drafts on the local home screen, and transfers drafts between paths or devices.

[Product page](https://monica-423.github.io/jianying-editing-suite/) · [Quick install](INSTALL_PROMPT.en.md) · [Agent guide](docs/AI_AGENT_GUIDE.en.md) · [Repository maintenance](AGENTS.en.md) · [Architecture](docs/ARCHITECTURE.en.md) · [Development](docs/DEVELOPMENT.en.md) · [ASC maintenance](docs/ASC_MAINTENANCE.en.md)

## Start with your AI agent

Send this request to an agent that supports Agent Skills:

> Fetch the Jianying Editing Skills Suite from https://github.com/Monica-423/jianying-editing-suite, follow INSTALL_PROMPT.en.md to deploy and attach it to this agent, then run the synthetic acceptance workflow. Import the test draft into Jianying Pro and confirm that it appears on the home screen, opens, and plays. Report each result and any remaining setup.

After setup, ask the `jianying-editing-suite` skill to edit a media folder and deliver an editable draft, or ask `jianying-draft-import` to validate and import a `Jianying-draft.zip`. The [installation checklist](INSTALL_PROMPT.en.md) includes the commands and acceptance criteria.

## Nine skills

| Skill | Main task |
| --- | --- |
| `jianying-editing-suite` | Coordinate the complete edit from source media to an editable draft |
| `jianying-media-prepare` | Copy, hash, decode-check, and sample source media |
| `jianying-media-analysis` | Analyze timed visuals and source audio |
| `jianying-voice-captions` | Create voice-over, aligned audio, and subtitles |
| `jianying-music` | Create or arrange music and mix around narration |
| `jianying-visual-assets` | Check covers, graphics, evidence images, and their sources |
| `jianying-draft-build` | Build numbered media packages and editable Jianying drafts |
| `jianying-draft-transfer` | Package and restore existing drafts across paths |
| `jianying-draft-import` | Validate a handoff ZIP, reconnect media, and register the draft |

The nine skills share the product deployment runtime. Each can also be invoked directly by name through a compatible agent host.

## Product workspaces and ASC

The product source repository is for development, debugging, acceptance, and releases. A separate product deployment workspace holds a fixed source snapshot, locked runtime, and private job data. The registered ASC workspace has its own development and deployment lifecycle. This repository contains commit-pinned source snapshots of its nine Jianying ASC suites for distribution. Product installation does not register or activate those ASC suites. See [ASC maintenance](docs/ASC_MAINTENANCE.en.md).

## Install and operate

The product targets Windows 11 x64 with Jianying Pro, PowerShell 7, Python 3.11+, and Git. A standard Git deployment stages a selected commit into a deployment workspace, installs its runtime, checks the native Jianying bridge, runs synthetic acceptance, and activates the skills:

```powershell
$repo = 'D:\JES\repo'
$deploy = 'D:\JES\app'
Set-Location -LiteralPath $repo
$stage = python -B .\scripts\deploy.py --workspace $deploy stage --ref main | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Source staging failed' }
& (Join-Path $stage.source 'scripts/setup.ps1') -Workspace $deploy
if ($LASTEXITCODE -ne 0) { throw 'Runtime setup failed' }
$run = Join-Path $stage.source 'scripts/run.ps1'
& $run -Workspace $deploy -SuiteArgs @('doctor')
& $run -Workspace $deploy -SuiteArgs @('acceptance', (Join-Path $deploy 'private/acceptance'))
python -B .\scripts\deploy.py --workspace $deploy activate $stage.commit
python -B .\scripts\deploy.py --workspace $deploy status
```

Follow the full [install checklist](INSTALL_PROMPT.en.md) to test native draft creation and import a synthetic draft into Jianying Pro. For day-to-day jobs, the runtime reads `deployment.json` to locate the active snapshot. Keep job sources and intermediate files under `private/jobs/<job>/`. Deliveries return to the source media folder under `剪映交付/<job>/`.

Cloud video understanding, speech recognition, and voice generation require `VOLC_AGENT_API_KEY` in the deployment runtime's `.local/runtime/.env`. Offline editing, draft packaging, and restoration remain available without that credential.

## Architecture and development

The repository's core modules include `src/suite.py` for workflow orchestration, `src/analyze.py` for media analysis, `scripts/run.ps1` for runtime-bound commands, `scripts/deploy.py` for fixed snapshots and skill links, and `scripts/release.py` for source archives. The vendored Jianying runtime is pinned and checked against SHA-256 manifests.

The maintained promotion path is `dev` → `test` → `main`. Develop on `dev`, promote through pull requests, and require Windows CI on `test` and `main`. See [repository maintenance](AGENTS.en.md), the [Agent guide](docs/AI_AGENT_GUIDE.en.md), [architecture](docs/ARCHITECTURE.en.md), and [development guide](docs/DEVELOPMENT.en.md).

## Platform and known limits

- Windows 11 x64, Jianying Pro (verified on `11.9.3.14945` and **`12.1.0.15067`** with `bun.exe` host binding and localized Windows process/index verification), and user-provided media are required for native editing and home-screen checks.
- Registering a draft on the Jianying home screen requires Jianying Pro to be closed while the local index is updated.
- Repackaging drafts manually edited and saved in Jianying Pro 11.9.3.14945 can change subtitle outlines or layout. Review the current [verification record](VERIFICATION.md) before transferring such drafts.

## Sources and licenses

The suite incorporates the [ClipSignal](https://github.com/yuxuan6426/clipsignal) editing workflow and the locked runtime from [Jianying Draft Collab](https://github.com/yuxuan6426/jianying-draft-collab). See [THIRD_PARTY.md](THIRD_PARTY.md) for attribution and license details.
