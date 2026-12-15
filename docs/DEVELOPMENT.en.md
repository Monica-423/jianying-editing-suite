# Development and Release Guide

[简体中文](DEVELOPMENT.md)

## Workspace modes

Use the product Git repository for development and debugging. Run `scripts/setup.ps1` there, then use the repository root as the development workspace. A separate product deployment workspace holds the selected source snapshot, locked runtime, and private job data.

Keep the registered ASC workspace separate. Maintain and deploy live ASC suites there. This repository's `asc/` directory contains source snapshots for product distribution.

## Checks

From the repository root, run the unit suite and build the public source archive into an empty output directory:

```powershell
python -B -m unittest discover -s tests -v
python -B scripts/release.py <empty-output-directory>
```

The archive builder checks the public file set, vendored runtime SHA-256 values, all nine ASC snapshots, and the generated archive contents.

For focused changes, run the relevant test module:

```powershell
python -B -m unittest discover -s tests -p test_handoff.py -v
python -B -m unittest discover -s tests -p test_analysis.py -v
python -B -m unittest discover -s tests -p test_deploy.py -v
```

After a Jianying upgrade or a change to native draft operations, also run `doctor`, the native `probe`, and synthetic `acceptance` in an isolated deployment workspace. Desktop visibility and playback are separate manual evidence.

## Change workflow

1. Start product changes from the current `dev` branch and read the relevant code, skill contract, and tests.
2. Use synthetic or redistributable media in tests and examples. Keep local job data under `private/jobs/`.
3. Update user-facing skills and entry documents when a command, delivery path, or workflow contract changes.
4. Keep `scripts/deploy.py` and `scripts/release.py` public file lists aligned when adding or removing files.
5. For vendored runtime changes, update both integrity manifests and `THIRD_PARTY.md`, then run the applicable upstream checks.
6. For ASC changes, commit and audit the suites in the registered ASC workspace, run `scripts/sync_asc_suites.py`, and review `asc/manifest.json` and the snapshot diffs.

## Branch promotion

The maintained path is `dev` → `test` → `main`. Push product work to `dev`, open a pull request to `test`, and wait for Windows CI. After it passes, open a pull request from `test` to `main`. The Windows workflow also validates source-archive construction.

## Release archive

After an accepted change reaches `main`, update the version in `scripts/release.py` when making a product release. Build the archive in an empty directory, create the version tag and GitHub Release from the accepted commit, and attach the source ZIP with `SHA256SUMS.txt`. Download the published assets and verify their SHA-256 values against the checksum file. Keep the verification record aligned with the checks actually performed.
