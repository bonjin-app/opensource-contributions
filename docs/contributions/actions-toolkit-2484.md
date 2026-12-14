# actions/toolkit #2484 — @actions/glob Windows paths in Rollup ESM bundles

- Upstream issue: https://github.com/actions/toolkit/issues/2484 (open, bug, unassigned)
- Status: investigated locally; no comment, PR, or submission made.
- Checked: 2026-12-14

## Finding

`@actions/glob@0.6.1` (minimatch@3) could silently fail to match existing Windows
paths when bundled as ESM with Rollup's default `@rollup/plugin-commonjs`
options: `require('path')` inside a try/catch was left unconverted, `require`
is unavailable in ESM, and minimatch fell back to a POSIX separator while the
filesystem item path remained backslash-delimited. This also affected
`@actions/cache@6.2.0`, whose `@actions/glob@^0.6.1` range could not select
0.7.0.

## Current state

The dependency-side fix appears to have already landed on `main`:

- `packages/glob`: `@actions/glob` 0.7.0, `minimatch: ^10.2.5`
- `packages/cache`: `@actions/cache` 6.3.0, `@actions/glob: ^0.7.0`

A comment on the issue (2026-09-21) reports Windows verification with Node
24.15.0 and Rollup 4.62.3: glob 0.6.1 returned `[]` when bundled, glob 0.7.0
matched both directly and bundled, and cache `resolvePaths()` recovered after
the isolated glob upgrade. PR #2474, mentioned in that comment, is closed and
was not merged; which change brought the current versions to `main` was not
determined here and is not claimed.

Remaining value is a Windows regression test that executes a Rollup-generated
ESM bundle, optional documentation of the 0.6.1 bundling pitfall and its
`ignoreTryCatch` workaround, and maintainer confirmation on closing the issue.
The repository README currently states contributions are not being taken, so a
comment proposing closure/test scope should precede any PR.

## Reproduction scope (honest)

- Read the issue, its comment, PR #2474 status, and current `main`
  package/pattern code (read-only).
- Ran a small self-written separator simulation illustrating the mismatch
  mechanism; this is not a minimatch or toolkit execution.
- Did **not** reproduce on Windows, execute a Rollup bundle, or run
  `@actions/glob`/`@actions/cache`. Windows results above are cited from the
  issue thread, not independently verified.
- Duplicate-PR keyword search was not exhaustive; the "already fixed"
  conclusion rests on current `main` versions plus the thread verification.
  Re-check open PRs for a bundle regression test before starting one.

Investigation and drafts were AI-assisted. No upstream submission was made.
