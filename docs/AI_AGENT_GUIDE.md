# AI Agent Guide

This repository builds and deploys a Windows Jianying editing skill suite. Use the checked-in source and recorded receipts as the task evidence. Begin with `AGENTS.md`, `README.md`, and the `SKILL.md` that owns the requested workflow.

## Source of truth

- `src/` owns suite-level orchestration, analysis, and portable archive behavior.
- `third-party/jianying-draft-collab/skills/jianying-draft-collab/assets/runtime/` is the pinned and locally patched runtime snapshot. Preserve its upstream provenance and both integrity manifests.
- `skills/` contains user-callable agent workflows. Keep descriptions and command examples consistent with the implementation.
- `scripts/release.py` defines which files enter the public source ZIP. Adding a developer document to the repository does not include it in the ZIP until the explicit file set is updated.
- `VERIFICATION.md` records observed acceptance and known platform limits. Distinguish native readback from a user-observed UI result.

## Safe development boundaries

- Use `private/jobs/<job>/` for local jobs, generated media, caches, and receipts. Keep `.local/`, `private/`, `.env`, `out/`, user media, and raw machine logs out of Git.
- Public examples and tests use synthetic or redistributable material. Do not copy a user's draft, source video, model response, environment file, or cache into the repository.
- Before editing, inspect `git status`, the owning implementation, tests, and manifest rules. Preserve existing user changes.
- Keep changes on `dev` until they pass the Windows checks. Promote through `test` and `main` with pull requests.
- Read release tags and `docs/DEVELOPMENT_LOG.md` before describing current behavior. A local receipt or an old release note may describe a different commit.

## Evidence and completion

Run the narrowest relevant test first, then `python -B -m unittest discover -s tests -v` and `python -B scripts/release.py <empty-output-directory>` when the change affects the top-level source package. For native Jianying changes, use an isolated draft root and verify native readback before registration. Record UI visibility and playback only when those outcomes were actually observed.

When updating the developer log, summarize accepted changes, exact commit or release identity, test evidence, and known limits. Store concise, reviewed engineering events instead of copying raw shell transcripts or unfiltered application logs.
