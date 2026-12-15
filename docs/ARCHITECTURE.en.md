# Architecture

[简体中文](ARCHITECTURE.md)

## Runtime boundary

The product repository contains the orchestrator, deployment and release tools, nine Agent Skills, tests, synthetic examples, and a hash-pinned upstream runtime. The upstream snapshot is guarded by `runtime-manifest.json` and `skill-manifest.json`.

The command path is `scripts/run.ps1` → `src/suite.py` → the pinned runtime scripts:

- `scripts/run.ps1` reads the deployment runtime configuration, selects the locked Python and FFmpeg, and dispatches the suite or a focused tool.
- `src/suite.py` coordinates media preparation, analysis, building, draft registration, portable handoff, restoration, and acceptance receipts.
- The pinned runtime provides rendering, narration and caption alignment, music mixing, visual interfaces, and Jianying native draft operations.

## Product workspaces and skill links

`scripts/deploy.py` exports a selected Git commit into `releases/<commit>/` in the separate product deployment workspace. That workspace keeps fixed source snapshots alongside `.local/runtime/` and private job data.

Activation creates forwarding `SKILL.md` files in supported host skill directories and records the active commit, source, skills, and clients in `deployment.json`. `deploy.py status` checks those links against the receipt.

Registered ASC suites have a separate workspace and lifecycle. The `asc/` directory in this product repository contains audited, commit-pinned source snapshots of the nine Jianying ASC suites. Including them in a product source archive does not register or activate them.

## Job data flow

1. `prepare` copies source media to `private/jobs/<job>/sources/`, calculates hashes, and checks decoding.
2. `analyze` records timed visual and audio evidence under the job's `engineering/` directory.
3. `build` creates a preview, numbered media package, editable draft, and registration receipt. Deliveries return to the original media folder under `剪映交付/<job>/`.
4. `pack`, `restore`, and `import-draft` validate handoff archives, reconnect media paths, perform native readback, and optionally update the local Jianying index.

## Repository map

| Path | Responsibility |
| --- | --- |
| `src/suite.py`, `src/analyze.py`, `src/portable.py` | Workflow, media analysis, and portable drafts |
| `scripts/run.ps1`, `scripts/setup.ps1` | Runtime selection, command dispatch, and setup |
| `scripts/deploy.py` | Product source snapshots and host skill links |
| `scripts/sync_asc_suites.py` | Export registered ASC commits into `asc/` |
| `scripts/release.py` | Validate and build the public source archive |
| `skills/*/SKILL.md` | Nine user-facing editing workflows |
| `asc/` | Nine ASC source snapshots and their revision manifest |
| `site/`, `.github/workflows/pages.yml` | Static product page and GitHub Pages deployment |
| `tests/` | Product and static-site checks |

## Integrity and persisted state

Job state and source mappings are stored in `state.json` and `sources.json`. Analysis, intermediate media, and registration receipts live under `engineering/`. `scripts/release.py` checks vendored file hashes and verifies archive members against source files. The ASC manifest records each included suite revision.
