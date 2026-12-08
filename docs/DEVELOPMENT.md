# Development Guide

## Environment

The supported host is Windows 11 x64 with PowerShell 7, Python 3.11 or later, Git, and Jianying Pro for native operations. The suite uses the workspace runtime under `.local/runtime/`. Configure cloud credentials in the runtime's local `.env` when a task needs Agent Plan, TTS, or ASR. Keep credentials out of source files and command output.

For an existing deployment workspace, use its staged source path from `deployment.json` and pass the same workspace to `scripts/run.ps1`. During development, the repository itself can be both source root and workspace after its runtime is prepared.

## Test and inspect

Run the repository tests and release archive check from the source root:

```powershell
python -B -m unittest discover -s tests -v
python -B scripts/release.py out
```

`out` must be a new or empty directory. The release script validates the explicit public file list and upstream manifests, writes the source ZIP, reads the ZIP back, and checks every included file. On a new machine or Jianying version, also run `doctor`, native acceptance, and the runtime's local smoke before claiming host-level support. See [VERIFICATION.md](../VERIFICATION.md) for observed coverage.

For focused checks, run a test module directly:

```powershell
python -B -m unittest discover -s tests -p test_handoff.py -v
python -B -m unittest discover -s tests -p test_analysis.py -v
python -B -m unittest discover -s tests -p test_deploy.py -v
```

The full pinned runtime test suite lives under `third-party/jianying-draft-collab/skills/jianying-draft-collab/assets/runtime/scripts/`. Use the configured runtime Python and FFmpeg paths when running it. Runtime-specific setup and checks are documented in the vendored `使用说明.md` and the individual runtime tests.

## Main command interface

Invoke the suite through the PowerShell wrapper so it selects the workspace runtime and configuration:

```powershell
$workspace = (Get-Location).Path
$run = Join-Path $workspace 'scripts/run.ps1'
$project = Join-Path $workspace 'private/jobs/sample-edit'

& $run -Workspace $workspace -SuiteArgs @('doctor')
& $run -Workspace $workspace -SuiteArgs @('prepare', $project, $inputFolder)
& $run -Workspace $workspace -SuiteArgs @('analyze', $project)
& $run -Workspace $workspace -SuiteArgs @('build', $project)
```

The suite CLI also exposes `pack`, `restore`, `import-draft`, `record-ui`, and `acceptance`. Use `python src/suite.py --help` with the selected runtime arguments or consult the matching skill instructions before adding or changing a command contract.

## Change workflow

1. Read `AGENTS.md`, the relevant skill instructions, and the owning implementation before editing.
2. Keep source media and test projects in ignored workspace paths. Use synthetic media in tests and public examples.
3. Update tests and user-facing skill documentation when a command or output contract changes.
4. If modifying vendored runtime files, update both runtime manifests and verify the outer skill manifest.
5. Run the focused test, all top-level tests, and the release archive check for the affected surface.
6. Push development work to `dev`. Promote a verified candidate to `test` through a pull request, then promote an accepted candidate to protected `main` through a pull request.

The Windows GitHub Actions workflow runs the top-level tests and source archive check on pushes and pull requests. A draft pull request runs the same check when it becomes ready for review. Check the result for the exact commit being promoted.

## Release process

The repository defines the source archive file list and version in `scripts/release.py`. Build into an empty directory, upload the source archive and `SHA256SUMS.txt` to a versioned GitHub Release, download the published asset again, and compare the downloaded hash with the manifest. Branches, release tags, and downloadable assets are separate deliverables.

The current branch progression and verified release state are recorded in [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md). Platform-specific evidence and known limits are in [VERIFICATION.md](../VERIFICATION.md).
