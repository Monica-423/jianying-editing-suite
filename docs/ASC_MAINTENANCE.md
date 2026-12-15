# ASC 2.0 development and maintenance

The Jianying product repository and the registered ASC workspace have separate jobs. Develop and maintain this repository through its `dev`, `test`, and `main` branches. Keep the live ASC suite registrations and deployments in the ASC workspace.

The ASC workspace registry contains nine independent Jianying suites. Each suite keeps its own ASC entry point, adapter, domain references, acceptance checks, and repair guide. The repository's `asc/` directory holds clean, commit-pinned snapshots of those suites for source distribution. The product install scripts continue to install the existing nine user-facing skills.

## Refreshing the bundled snapshots

After committing and auditing the nine suites in the registered ASC workspace, sync them from a clean checkout:

```powershell
python -B scripts/sync_asc_suites.py --workspace-root D:\EveOfRSI\workspace-showcase
```

The command checks the registry revisions against each suite's `HEAD`, requires clean suite checkouts, and exports tracked files from those commits. It writes the resulting revisions to `asc/manifest.json`.

## Verification

Run the repository checks and build the public source archive into an empty directory:

```powershell
python -B -m unittest discover -s tests -v
python -B scripts/release.py <empty-output-directory>
```

The release builder checks that the archive includes all nine complete ASC suite trees and that every bundled suite revision matches the manifest. GitHub Pages runs its static site checks when `site/` changes or the workflow is dispatched.

## Release boundaries

The product deployment workspace contains fixed product source snapshots and private runtime data. ASC suite snapshots in a product release are source distribution artifacts. They do not register or activate suites in an agent host. Deploy or update the registered ASC suites from the ASC workspace using the suite's own ASC workflow.
