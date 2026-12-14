# Utopia Database #1119 — native regression patch

Upstream issue: https://github.com/utopia-php/database/issues/1119

This package prepares a narrow upstream-ready change against main commit `aae09127cd8ee1f945ed3d827719eb376e8e0e36`. The issue and earlier Appwrite A/B evidence are real; the new native suite is not yet claimed as passed. No upstream branch or PR has been created.

- `fix.patch`: restrict the unchanged-document shortcut to existing rows (one guard).
- `regression-tests.patch`: four focused tests in the upstream DocumentTests scope. They check missing required attributes, mixed batch rollback, default-valued new documents, and existing no-op behavior.
- `verify_junit.py`: exact result verifier. The original library must fail the three new regression assertions and pass the four controls; the candidate must pass all seven, without skipped tests or errors.
- `LICENSE.upstream`: Utopia's MIT license for the patch context.

The CI uses Utopia's own pinned checkout, Composer lock, Dockerfile, PHPUnit configuration, and PostgreSQL, MariaDB, and SQLite adapter tests. This is focused adapter coverage, not the entire upstream matrix. It runs on a disposable GitHub-hosted runner only.

## Prepare a review branch after creating the fork

```sh
git clone https://github.com/bonjin-app/database.git
cd database
git remote add upstream https://github.com/utopia-php/database.git
git fetch upstream main
git switch -c fix-1119-validate-new-id-only-upserts upstream/main
git apply --check ../opensource-contributions/repro/utopia-1119/regression-tests.patch
git apply ../opensource-contributions/repro/utopia-1119/regression-tests.patch
git apply --check ../opensource-contributions/repro/utopia-1119/fix.patch
git apply ../opensource-contributions/repro/utopia-1119/fix.patch
git diff --check
```

Inspect the patch and run the native tests before committing or opening a PR. If upstream changes conflict, rebase and reverify instead of forcing. Follow the maintainer's feedback. No automatic upstream posting or merging.
