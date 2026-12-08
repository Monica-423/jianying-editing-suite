# Architecture

## Runtime boundaries

The repository contains the suite-owned command layer, deployment and release tools, skills, tests, examples, and a hash-locked copy of the upstream Jianying draft workflow. The upstream copy is stored under `third-party/jianying-draft-collab/skills/jianying-draft-collab/`. Its file inventory is recorded in `runtime-manifest.json` and the enclosing `skill-manifest.json`.

The command path is `scripts/run.ps1` → `src/suite.py` → the pinned runtime under `third-party/.../assets/runtime/scripts/`. `run.ps1` selects the workspace runtime and passes workspace paths into the suite. `suite.py` coordinates preparation, analysis, build, delivery, draft registration, recovery, and receipt updates. The runtime owns media rendering, voice and music processing, visual analysis adapters, and native Jianying operations.

`scripts/deploy.py` stages an immutable source snapshot at `releases/<commit>/` inside a selected deployment workspace. Activation creates user-level forwarding skill entry points for the staged version. The deployment workspace has its own `.local/runtime/` and `private/` directories. Project data and runtime state stay outside the source tree.

## Project data flow

```mermaid
flowchart LR
    Input["Original media folder"] --> Prepare["prepare"]
    Prepare --> Sources["private/jobs/<job>/sources/"]
    Sources --> Analyze["analyze · timed visual and audio evidence"]
    Analyze --> Plan["production-plan.json"]
    Plan --> Build["build · preview and editable draft"]
    Build --> Engineering["engineering/ · caches and receipts"]
    Build --> Delivery["delivery/ · numbered media package"]
    Delivery --> Return["Original folder/剪映交付/<job>/"]
    Build --> Register["Jianying draft root and index"]
    Zip["Handoff ZIP"] --> Import["import-draft"]
    Import --> Register
```

`prepare` copies each source video into the job, verifies its SHA-256, decodes it, and records the original path and delivery directory in `sources.json`. Analysis and build read the project copy. `engineering/` holds intermediate files and receipts. `delivery/` holds generated project outputs. The build publishes the numbered import package and editable draft back to the original input folder. A handoff ZIP is included only when requested.

Draft restoration validates archive entries and media, rewrites paths for the destination, reads the result through the native bridge, and can update Jianying's draft index. `import-draft` selects that registration path. `record-ui` stores user-observed homepage and playback outcomes separately from native readback.

## Repository map

| Path | Responsibility |
| --- | --- |
| `src/suite.py` | Command orchestration, workspace checks, delivery publication, restoration, and receipts. |
| `src/analyze.py` | Chunked source-time visual and speech analysis. |
| `src/portable.py` | Archive verification, path rewriting, safe extraction, and portable draft packaging. |
| `third-party/.../scripts/video.py` | Source preparation, plan validation, preview, import package, draft construction, and project validation. |
| `third-party/.../scripts/pipeline.py` | Runtime configuration, TTS/ASR calls, subtitle alignment, and media support. |
| `third-party/.../scripts/native_runtime.py` and `native_bridge.py` | Jianying discovery, capability checks, native reads, draft operations, and verification. |
| `third-party/.../scripts/music*.py` | Score rendering, voice-aware mixing, and music receipts. |
| `third-party/.../scripts/vision.py` and `visual_assets.py` | Vision requests, image audit, and asset provenance. |
| `skills/*/SKILL.md` | Agent-facing entry points and task-specific workflow instructions. |
| `scripts/deploy.py` and `scripts/release.py` | Immutable deployment staging, skill activation, and public source packaging. |
| `tests/` | Top-level analysis, deployment, archive, and recovery regression tests. |
| `examples/` | Synthetic production plans and visual asset manifests. |

## Persistent state

Job state is described by `state.json` and `sources.json`. Skills and scripts write intermediate and delivery receipts under `engineering/`. Registration data is recorded in `engineering/registration.json`; editor observations are added by `record-ui`. The delivery copy omits source machine paths from its public `timeline.json` and relinks the editable draft to delivered media.

The runtime manifest controls source integrity. A runtime source change must update its manifest entry. The outer skill manifest must then describe the changed runtime manifest and changed files. The release builder checks these hashes before creating an archive.
