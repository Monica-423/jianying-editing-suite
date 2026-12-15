# Agent Usage and Maintenance Guide

[简体中文](AI_AGENT_GUIDE.md)

This guide has two tracks. Use the first for editing and draft-transfer work. Use the second when maintaining the product repository.

## For agents using the product

### Find the active workspace

- **Installed product:** Read `deployment.json` in the deployment workspace, join its `source` value to that workspace, and call the resulting `scripts/run.ps1` with `-Workspace <deployment-workspace>`.
- **Development checkout:** Set the workspace and source root to the product repository and run its `scripts/run.ps1`. Use `-RuntimeRoot` only when reusing a separate runtime is intended.

### Route a request to a skill

Read the selected `skills/<name>/SKILL.md` before running its workflow.

| User request | Skill |
| --- | --- |
| Complete edit from source media to editable draft | `jianying-editing-suite` |
| Hash, decode, and sample media | `jianying-media-prepare` |
| Analyze visuals and source audio | `jianying-media-analysis` |
| Create narration and aligned captions | `jianying-voice-captions` |
| Create or arrange music and mix around narration | `jianying-music` |
| Review image sources and visual assets | `jianying-visual-assets` |
| Build numbered media packages and drafts | `jianying-draft-build` |
| Package or restore an existing draft | `jianying-draft-transfer` |
| Validate and import a handoff ZIP | `jianying-draft-import` |

### Keep job data in the deployment workspace

The runtime stores copied media and intermediate evidence in `private/jobs/<job>/`. `sources.json` records source hashes, durations, and return paths. Deliveries go back to the original media folder under `剪映交付/<job>/`.

Before a new installation or Jianying upgrade, run `doctor`, the native `probe`, and synthetic `acceptance`. Close Jianying Pro before writing its home-screen index. Reopen it to check the resulting card and playback. Cloud analysis, recognition, and narration require `VOLC_AGENT_API_KEY` in the deployment runtime's `.local/runtime/.env`.

## For repository maintainers

1. Read the root [AGENTS.md](../AGENTS.md), [architecture](ARCHITECTURE.md), and [development log](DEVELOPMENT_LOG.md), then check the current branch and worktree state.
2. Make product changes on `dev`. Read the implementation and relevant tests before changing a documented command or contract.
3. Run the relevant unit tests and source-archive validation. Promote `dev` to `test`, then `test` to `main` through pull requests and required Windows CI.

When changing public files, keep `scripts/deploy.py` and `scripts/release.py` file lists aligned. When changing vendored runtime files, update the integrity manifests and third-party notices. For ASC changes, update the registered ASC workspace first, then sync audited commits into this repository's `asc/` snapshots. These snapshots do not change live ASC registration or deployment.

Automated tests, archive checks, native draft readback, and Jianying desktop playback are separate evidence levels. Report only the level actually observed. See the [ASC maintenance guide](ASC_MAINTENANCE.en.md) for workspace boundaries.
