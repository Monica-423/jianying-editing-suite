# jianying-editing-suite

[中文](README.md) · [Product Page](https://monica-423.github.io/jianying-editing-suite/) · [Install Checklist](INSTALL_PROMPT.en.md) · [Maintenance Guide](AGENTS.en.md) · [Verification](VERIFICATION.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-en-dark.svg">
  <img src="docs/assets/cover-en-light.svg" width="100%" alt="jianying-editing-suite · Jianying Editing Skills Suite">
</picture>

## Let Your AI Handle the Rough Cut, Then Fine-Tune Directly in Jianying Pro

Reviewing raw clips, drafting voiceovers, aligning subtitles, ducking background music, and placing tracks by hand takes most of the effort in short-form editing. `jianying-editing-suite` packages media preparation, video/audio analysis, narration and captions, music mixing, visual asset checks, native draft building, home-screen registration, and portable draft transfer into 9 modular Agent Skills for Windows 11 x64—verified on Jianying Pro `11.9.3.14945` and `12.1.0.15067`.

**Explore the product guide and test evidence**: visit the [product page](https://monica-423.github.io/jianying-editing-suite/) for the 4-track layout and delivery folder structure, or read [VERIFICATION.md](VERIFICATION.md) for cold-start installation and Jianying 12.1 checks.

<details><summary>Expand one-sentence AI Agent prompt and setup commands</summary>

> Fetch the Jianying Editing Skills Suite from https://github.com/Monica-423/jianying-editing-suite, follow INSTALL_PROMPT.en.md to deploy and mount it for this agent, verify with synthetic media, import the test draft onto the Jianying Pro home screen, and report results and remaining settings.

```powershell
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
```

</details>

## Operating Loop

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-en-dark.svg">
  <img src="docs/assets/workflow-en-light.svg" width="100%" alt="Jianying Editing Skills Suite four-stage operating loop">
</picture>

1. **Isolated copy & media analysis**: `prepare` stages read-only copies and SHA-256 records inside `private/jobs/<job>/` without touching original files; `analyze` extracts timestamped visual and speech cues.
2. **Voice, captions & ducked music**: Builds aligned narration tracks, readable single-line SRT captions, and background music that ducks under speech.
3. **Fingerprint-bound native draft & readback**: Selects the verified host binary (`vebun.exe` on `11.9`, `bun.exe` on `12.1.0.15067`), compiles 4 editable tracks plus a standalone preview MP4, and validates read-back.
4. **Structured delivery & home registration**: Writes numbered folders (`001`–`004`) back into the source folder, checks Jianying process state safely on localized Windows, backs up and verifies `root_meta_info.json`, and optionally exports `Jianying-draft.zip`.

## Nine Skills & Docs

- **Core workflow**: `jianying-editing-suite`, `jianying-media-prepare`, `jianying-media-analysis`
- **Media tracks**: `jianying-voice-captions`, `jianying-music`, `jianying-visual-assets`
- **Drafts & transfer**: `jianying-draft-build`, `jianying-draft-transfer`, `jianying-draft-import`
- **Guides**: [INSTALL_PROMPT.en.md](INSTALL_PROMPT.en.md) · [AGENTS.en.md](AGENTS.en.md) · [AI Agent Guide](docs/AI_AGENT_GUIDE.en.md) · [Architecture](docs/ARCHITECTURE.en.md) · [Development](docs/DEVELOPMENT.en.md) · [ASC Maintenance](docs/ASC_MAINTENANCE.en.md)
- **Downstream example**: [yuanbao-cutaway](https://github.com/yuxuan6426/yuanbao-cutaway) uses Tencent Yuanbao SearchPro to source public-domain B-roll and invokes this suite to build Jianying 12.1 drafts.

## Platform Limits & License

- Requires Windows 11 x64 and Jianying Pro (`11.9.3.14945` / `12.1.0.15067` verified). Cloud analysis/TTS/ASR require `VOLC_AGENT_API_KEY` in `.local/runtime/.env`; offline editing and transfer run without keys.
- Exit Jianying Pro before registering drafts onto the home screen. Repackaging drafts manually saved inside Jianying may alter subtitle styling; see [VERIFICATION.md](VERIFICATION.md).
- Built on **[ShengSheng · Eve of RSI (ASC 2.0 v2.1)](https://github.com/yuxuan6426/eve-of-rsi)**: all nine cell snapshots under `asc/suites/` carry the upgraded `ensure` / `compact` and cross-host shell-hook kernel.
- Incorporates [ClipSignal](https://github.com/yuxuan6426/clipsignal) and [jianying-draft-collab](https://github.com/yuxuan6426/jianying-draft-collab). See [LICENSE](LICENSE) and [THIRD_PARTY.md](THIRD_PARTY.md).
