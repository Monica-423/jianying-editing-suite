<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-en-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-en-light.svg" />
    <img alt="jianying-editing-suite · Jianying Editing Skills Suite" src="docs/assets/cover-en-light.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong> · <a href="https://monica-423.github.io/jianying-editing-suite/">Product Page</a> · <a href="INSTALL_PROMPT.en.md">Install Checklist</a> · <a href="VERIFICATION.md">Verification</a> · <a href="AGENTS.en.md">Maintenance Guide</a>
</p>

<p align="center">
  <img alt="Windows 11 x64" src="https://img.shields.io/badge/Platform-Windows%2011%20x64-0F172A?style=flat-square" />
  <img alt="Jianying Pro" src="https://img.shields.io/badge/Jianying%20Pro-11.9%20%7C%2012.1-C2410C?style=flat-square" />
  <img alt="9 Modular Skills" src="https://img.shields.io/badge/Agent%20Skills-9%20Modular-1E3A5F?style=flat-square" />
  <img alt="ASC 2.0 v2.2" src="https://img.shields.io/badge/ASC%202.0-v2.2%20Kernel-334155?style=flat-square" />
</p>

---

> **Hand a folder of raw clips to your AI for the rough cut, then open Jianying Pro ready for fine-tuning.**

Most editing time rarely goes to the final polish—it goes to scrubbing dozens of raw clips, selecting takes, drafting narration, timing single-line captions, ducking music under speech, and assembling timeline tracks by hand. One accidental overwrite in the source folder, or writing the draft index while Jianying Pro is open, can undo hours of work.

**`jianying-editing-suite`** packages media staging, timestamped video/audio analysis, narration and captions, auto-ducked music mixing, visual asset checks, native 4-track draft compilation, safe home-screen registration, and portable handoff transfer into **9 modular Agent Skills** for Windows 11 x64—verified on Jianying Pro `11.9.3.14945` and `12.1.0.15067`. Visit the [product page](https://monica-423.github.io/jianying-editing-suite/) for the 4-track layout and delivery tree, or read [VERIFICATION.md](VERIFICATION.md) for cold-start and version-binding evidence.

## Why Use It? 5 Concrete Benefits

| Recurring Editing Pain Point | How `jianying-editing-suite` Solves It | Practical Outcome |
| :--- | :--- | :--- |
| **1. Raw footage folders get messy or overwritten** | `prepare` stages read-only copies with SHA-256 manifests under `private/jobs/<job>/` and returns numbered deliverables (`001`–`004`) | **Zero mutation of source media**: iterate freely while keeping audio, video, image, and caption outputs cleanly sorted |
| **2. Version upgrades break generated drafts** | SHA-256 host fingerprinting binds the native runtime (`vebun.exe` on `11.9`, `bun.exe` on `12.1.0.15067`) and runs native read-back checks | **Genuine editable 4-track drafts + preview MP4**: open directly in Jianying Pro with every caption, voice, video, and music track intact |
| **3. Writing the home-screen index risks corruption** | Runs byte-level `tasklist` process checks, backs up `root_meta_info.json`, writes atomically, and reads back every entry | **Safe home-screen registration on localized Windows**: new drafts appear immediately without risking existing projects |
| **4. Moving drafts to another PC breaks media links** | `--handoff-zip` packs `Jianying-draft.zip`, and `jianying-draft-import` validates and rewrites host paths on import | **Lossless cross-machine handoff**: collaborators restore drafts onto their own Jianying Pro home screen in one step |
| **5. Re-running the entire pipeline for one step** | Split into 9 standalone skills plus embedded [ASC 2.0 v2.2](https://github.com/yuxuan6426/eve-of-rsi) cell snapshots (`contract`, `resolve`, `ensure`, `compact`) | **Invoke only the stage you need**: offline rough cuts, score-based music, and draft transfer run without any cloud API keys |

## AI-Native One-Click Entry (Paste Into Any Coding Agent)

Copy the prompt below into **Codex / Antigravity / Claude Code / WorkBuddy / Cursor** to deploy, mount, and verify the suite with synthetic media:

```text
Fetch the Jianying Editing Skills Suite from https://github.com/Monica-423/jianying-editing-suite, follow INSTALL_PROMPT.en.md to deploy and mount it for this agent.

[Reference Paths]
- Repository: https://github.com/Monica-423/jianying-editing-suite
- Install Checklist: https://github.com/Monica-423/jianying-editing-suite/blob/main/INSTALL_PROMPT.en.md
- Maintenance Guide: https://github.com/Monica-423/jianying-editing-suite/blob/main/AGENTS.en.md
- Verification Log: https://github.com/Monica-423/jianying-editing-suite/blob/main/VERIFICATION.md

[Execution Steps]
1. Verify Windows 11 x64 and installed Jianying Pro version (11.9.3.14945 / 12.1.0.15067), then deploy and mount per INSTALL_PROMPT.en.md.
2. Run doctor and synthetic-media acceptance checks to verify 4-track draft build, standalone preview MP4, and native read-back.
3. Import the test draft onto the Jianying Pro home screen and verify it is visible, openable, and playable.
4. Report the deployment path, matched host fingerprint, verification results, and any optional settings (such as VOLC_AGENT_API_KEY).
```

## How It Works (Four-Stage Operating Loop)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-en-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-en-light.svg" />
    <img alt="Jianying Editing Skills Suite four-stage operating loop" src="docs/assets/workflow-en-light.svg" width="96%" />
  </picture>
</p>

1. **Isolated copy & media analysis**: `prepare` stages read-only copies and SHA-256 records inside `private/jobs/<job>/` without touching original files; `analyze` extracts timestamped visual and speech cues (falling back to frame extraction if the vision model is image-only).
2. **Voice, captions & ducked music**: Compiles aligned narration tracks, readable single-line SRT captions, and background music that ducks automatically under speech.
3. **Fingerprint-bound native draft & read-back**: Selects the verified host binary (`vebun.exe` on `11.9`, `bun.exe` on `12.1.0.15067`), builds 4 editable tracks plus a standalone preview MP4, and verifies read-back.
4. **Structured delivery & home registration**: Writes numbered folders (`001`–`004`) back into the source directory, checks Jianying process state safely on localized Windows, backs up and verifies `root_meta_info.json`, and optionally exports `Jianying-draft.zip`.

## Nine Modular Skills & Downstream Example

| Layer | Skill | Responsibility |
| :--- | :--- | :--- |
| **Orchestration & Understanding** | `jianying-editing-suite` | End-to-end rough-cut coordinator from raw clips to registered draft |
| | `jianying-media-prepare` | Read-only staging, SHA-256 manifest, and decode validation |
| | `jianying-media-analysis` | Timestamped visual action and speech extraction |
| **Audio & Visual Tracks** | `jianying-voice-captions` | Aligned voiceover synthesis and single-line SRT captions |
| | `jianying-music` | Original/licensed score rendering with speech-aware ducking |
| | `jianying-visual-assets` | Cover and visual insert verification |
| **Draft Build & Transfer** | `jianying-draft-build` | Fingerprint-bound native 4-track compilation and home registration |
| | `jianying-draft-transfer` | Portable `Jianying-draft.zip` export and cross-path restore |
| | `jianying-draft-import` | Validate external handoff archives and import to home screen |

- **Downstream example**: [yuanbao-cutaway](https://github.com/yuxuan6426/yuanbao-cutaway) pairs Tencent Yuanbao SearchPro to source public-domain B-roll for talking-head videos and invokes this suite to build Jianying 12.1 drafts.

## 3-Minute Quickstart (Windows PowerShell)

```powershell
# 1. Stage main, set up isolated runtime, verify doctor & synthetic acceptance
$deploy = Join-Path $HOME 'jianying-editing-suite'
$stage = python -B .\scripts\deploy.py --workspace $deploy stage --ref main | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Source staging failed' }
& (Join-Path $stage.source 'scripts/setup.ps1') -Workspace $deploy
if ($LASTEXITCODE -ne 0) { throw 'Runtime setup failed' }
$run = Join-Path $stage.source 'scripts/run.ps1'
& $run -Workspace $deploy -SuiteArgs @('doctor')
& $run -Workspace $deploy -SuiteArgs @('acceptance', (Join-Path $deploy 'private/acceptance'))
python -B .\scripts\deploy.py --workspace $deploy activate $stage.commit
python -B .\scripts\deploy.py --workspace $deploy status

# 2. Daily rough-cut commands
& $run -Workspace $deploy -SuiteArgs @('prepare', $project, $inputFolder)
& $run -Workspace $deploy -SuiteArgs @('analyze', $project)
& $run -Workspace $deploy -SuiteArgs @('build', $project)
```

## Documentation Navigation

| Guide | Scope |
| :--- | :--- |
| [INSTALL_PROMPT.en.md](INSTALL_PROMPT.en.md) | Cold-start installation and acceptance checklist |
| [docs/AI_AGENT_GUIDE.en.md](docs/AI_AGENT_GUIDE.en.md) | Dual-track agent invocation and delivery layout |
| [docs/ARCHITECTURE.en.md](docs/ARCHITECTURE.en.md) | Native 4-track draft internals and isolation boundaries |
| [VERIFICATION.md](VERIFICATION.md) | Verified receipts for Jianying `11.9.3.14945` and `12.1.0.15067` |
| [docs/DEVELOPMENT.en.md](docs/DEVELOPMENT.en.md) | Local development, test suite, and release builds |
| [docs/ASC_MAINTENANCE.en.md](docs/ASC_MAINTENANCE.en.md) | Syncing and auditing the 9 snapshots under `asc/suites/` (see [asc/README.md](asc/README.md)) |
| [AGENTS.en.md](AGENTS.en.md) | Branch promotion and maintenance rules |

## Platform Limits, ASC 2.0 Ecosystem & License

- **Runtime & keys**: Requires Windows 11 x64 and Jianying Pro (`11.9.3.14945` / `12.1.0.15067` verified). Cloud analysis, TTS, and ASR require `VOLC_AGENT_API_KEY` in `.local/runtime/.env`; offline editing, score rendering, and draft transfer run with zero keys.
- **Registration note**: Save and close Jianying Pro before registering drafts onto the home screen. Repackaging drafts manually saved inside Jianying may alter subtitle styling; see [VERIFICATION.md](VERIFICATION.md).
- **ASC 2.0 v2.2 cell ecosystem**: All nine snapshots under `asc/suites/` run the **[ShengSheng · Eve of RSI (ASC 2.0 v2.2)](https://github.com/yuxuan6426/eve-of-rsi)** 17-file kernel (`ensure`, `compact`, `contract`, `resolve`, topology validation, and cross-host shell-hook compatibility).
- **Provenance & license**: Incorporates [ClipSignal](https://github.com/yuxuan6426/clipsignal) and [jianying-draft-collab](https://github.com/yuxuan6426/jianying-draft-collab). See [LICENSE](LICENSE) and [THIRD_PARTY.md](THIRD_PARTY.md).
