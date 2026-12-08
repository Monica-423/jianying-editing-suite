# Development Log

This file records reviewed engineering milestones for contributors who resume work from the repository. It summarizes source changes and validation evidence. User media, credentials, caches, full shell transcripts, and application-private logs remain in local workspaces.

## 2026-12-08 · v0.1.0 and workspace delivery

### Delivered behavior

- `prepare` copies videos into `private/jobs/<job>/sources/`, verifies hashes, records their input directory, and creates timed source evidence.
- `build` publishes a numbered import package and editable draft into `剪映交付/<job>/` under the user's input folder. The handoff ZIP is optional.
- `import-draft` verifies and restores a handoff ZIP, relinks local media, reads the draft through the native bridge, and registers it in the configured Jianying draft root.
- The release workflow runs Windows tests and validates the explicit source archive. Draft pull requests run checks when opened, synchronized, reopened, or marked ready for review.

### Branch and release identity

| Ref | Commit | Purpose |
| --- | --- | --- |
| `dev` | `1f30559` | Integrated development source and final acceptance record. |
| `test` | `7b90466` | Candidate branch after Windows checks. |
| `main` | `4c01b5f` | Stable source for `v0.1.0`. |
| `v0.1.0` | Tagged on `main` | First public source release. |

The first release source archive contains 157 files. Its SHA-256 is recorded in the release's `SHA256SUMS.txt`. Windows Actions run [47997491745](https://github.com/Monica-423/jianying-editing-suite/actions/runs/47997491745) passed the unit suite and release archive check on the final `main` source.

### Local acceptance

- Top-level unit suite: 14 tests passed.
- Isolated deployment `doctor` and local `smoke` passed. The smoke run made no network calls and did not register a desktop draft.
- A synthetic video passed `prepare`. Its project copy hash matched the recorded source hash.
- An accepted handoff ZIP passed `import-draft` in an isolated draft root. Native readback verified four tracks, four segments, three local media references, and the registered draft identity.
- The published GitHub source archive was downloaded again and matched the SHA-256 in the uploaded checksum file.

### Known limits

- On Jianying Pro 11.9.3.14945, repacking a draft saved from the editor can change subtitle outline or layout. See [VERIFICATION.md](../VERIFICATION.md).
- This acceptance did not verify the homepage card, in-app playback, or a second device.
- A Windows CI failure on an unnormalized temporary Windows short path was fixed by comparing resolved paths. The corrected test passed locally and in the Windows Actions run.

## How to add entries

Add a dated section when a change alters a supported workflow, a release, an important validation result, or an integration contract. Include the relevant ref or commit and the evidence a developer can reproduce. Do not paste environment variables, user paths, raw media data, credentials, or whole CI logs.
