# ASC 2.0 Development and Maintenance

[简体中文](ASC_MAINTENANCE.md)

The Jianying product repository and the registered ASC workspace have different responsibilities. Develop, accept, and release product changes through this repository's `dev`, `test`, and `main` branches. The ASC workspace owns the source of registered suites, their registration records, and their live deployments.

The ASC registry contains nine independent Jianying suites. Each suite retains its own ASC entry point, adapter, domain references, acceptance checks, and repair guide. This repository's `asc/` directory contains committed, audited, revision-pinned source snapshots for product source distribution. Product installation continues to install the existing nine user-facing skills.

## Refresh the bundled ASC snapshots

First commit and audit the suite changes in the registered ASC workspace. Then run this command from a clean product checkout:

```powershell
python -B scripts/sync_asc_suites.py --workspace-root D:\EveOfRSI\workspace-showcase
```

The sync command requires each registry revision to match its suite `HEAD` and each suite checkout to be clean. It exports tracked files from those commits and updates `asc/manifest.json`. Review the snapshots and manifest before promoting the product repository change.

## Product repository checks

```powershell
python -B -m unittest discover -s tests -v
python -B scripts/release.py <empty-output-directory>
```

The source archive builder checks the nine complete ASC suites and their revisions in `asc/manifest.json`. GitHub Pages remains an independent static site workflow. Documentation updates do not change the page content or styling.

## Registration and deployment boundary

ASC snapshots in a product release are source-distribution files. They do not register or activate suites in an agent host. Register or update live ASC suites in the ASC workspace using each suite's own workflow and entry point. The product `deployment.json` and fixed source snapshots manage the Jianying product skills only.
