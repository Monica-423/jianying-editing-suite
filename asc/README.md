# ASC 2.0 suite snapshots

This directory contains immutable source snapshots of the nine Jianying ASC 2.0 suites (upgraded to the [ShengSheng · Eve of RSI v2.2](https://github.com/yuxuan6426/eve-of-rsi) 17-file kernel with `ensure`, `compact`, `contract`, `resolve`, and topology validation) registered in the development workspace. The product repository remains the source for the Jianying application and its user installation workflow. ASC registration and deployment continue to use the separate ASC workspace.

`manifest.json` records the source commit for each suite. The snapshots contain each suite's ASC entry point, shared runtime, domain adapter, reference material, rules, and repair instructions. Local environments and task data are excluded by Git archive.

To refresh the snapshots after updating the registered suites, run from the product repository root:

```powershell
python -B scripts/sync_asc_suites.py --workspace-root D:\EveOfRSI\workspace-showcase
```

Then run the release and test checks described in [ASC maintenance](../docs/ASC_MAINTENANCE.md).
