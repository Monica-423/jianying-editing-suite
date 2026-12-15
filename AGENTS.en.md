# Repository Maintenance

[简体中文](AGENTS.md)

This repository develops and releases a Windows 11 x64 suite of nine Jianying editing skills. It includes the orchestration layer, multi-client deployment tools, synthetic examples, and a hash-pinned upstream runtime.

## Source ownership

| Path | Responsibility |
| --- | --- |
| `src/` | Workflow orchestration, media analysis, and portable draft handling |
| `skills/*/SKILL.md` | Nine user-facing Agent Skill contracts |
| `scripts/` | Runtime commands, setup, snapshot deployment, ASC snapshot sync, and release archives |
| `docs/` | User, agent, architecture, development, and ASC maintenance guides |
| `site/` | Static product page deployed by `.github/workflows/pages.yml` |
| `third-party/jianying-draft-collab/` | Hash-pinned upstream runtime and its manifests |
| `asc/` | Commit-pinned source snapshots of nine registered ASC suites |

## Workspace boundaries

Use this Git repository for product development and maintenance. Use a separate product deployment workspace for fixed product snapshots, the locked runtime, and private job data. Maintain registered ASC suite checkouts and their live registrations in the ASC workspace. Updating `asc/` only refreshes the product repository's distribution snapshots. It does not register, deploy, or activate ASC suites.

## Common checks

```powershell
python -B -m unittest discover -s tests -v
python -B scripts/release.py <empty-output-directory>
```

The release builder verifies the upstream runtime hashes and includes the full ASC suite snapshots from `asc/manifest.json`.

## Change rules

- Keep `.env`, `.local/`, `private/`, `out/`, user media, and real drafts out of Git.
- When changing public files, review the source archive and deployment file lists in `scripts/release.py` and `scripts/deploy.py`.
- Changes to the vendored runtime require matching updates to its manifests and `THIRD_PARTY.md`, plus the runtime regression checks.
- Refresh ASC snapshots only after the registered ASC workspace has committed and audited the suites. Run `scripts/sync_asc_suites.py` against that workspace, then review `asc/manifest.json` and every snapshot diff.

## Branch promotion and release

Develop on `dev`, promote to `test` by pull request after local checks, then promote to `main` by pull request after Windows CI passes. Create version tags and GitHub Releases from the accepted `main` commit. Release archive and checksum instructions are in [the development guide](docs/DEVELOPMENT.en.md).

## More entry points

- [Install and acceptance checklist](INSTALL_PROMPT.en.md)
- [Agent usage and maintenance guide](docs/AI_AGENT_GUIDE.en.md)
- [Architecture](docs/ARCHITECTURE.en.md)
- [ASC workspace boundary and snapshot flow](docs/ASC_MAINTENANCE.en.md)
- [Release verification record](VERIFICATION.md)
