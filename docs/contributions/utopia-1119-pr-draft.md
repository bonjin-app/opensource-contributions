# Draft upstream PR — fix(upsert): validate new ID-only documents

**Not submitted.** Draft text for a future PR, subject to human review, native test completion and a fork/branch based on current upstream main.

## What does this PR do?

Fixes #1119. A new ID-only document can be classified as unchanged against an empty stored document, causing bulk upsert to skip it before structure validation. The unchanged-document optimization should apply only to existing documents.

Restrict the shortcut to a non-empty stored document. This retains the existing authorization ordering and no-op path; it does not change the transaction implementation or solve concurrent stale-read issue #12960.

Add four focused upstream `DocumentTests` regression tests: required-field validation for a new ID-only document; mixed-batch rollback; optional default applied to a new ID-only document; existing ID-only no-op and unchanged timestamp.

## Test Plan

Completed:

- [Real Appwrite 2.8.0 / PostgreSQL A/B test](https://github.com/bonjin-app/opensource-contributions/actions/runs/49208185322): stock 6/9 contract matches, candidate 9/9. Original dependency blob verified; the single-condition candidate was applied only to the disposable test container. PHP syntax passed.

In progress / must verify before submission:

- [Native upstream PHPUnit workflow](https://github.com/bonjin-app/opensource-contributions/actions/runs/49217801978), using exact main commit `aae09127cd8ee1f945ed3d827719eb376e8e0e36` and upstream Docker/Composer setup. Patch application and `git diff --check` succeeded on the pinned source. The native test result is not yet established.
- PostgreSQL, MariaDB, SQLite targeted tests: three expected regression failures on stock and four positive controls; seven passes on candidate per adapter. Verify actual JUnit outcomes, do not infer a pass from CI scheduling.
- Recheck current upstream main and overlapping changes before PR.

The [patch package](../../repro/utopia-1119/) contains the minimal source diff, regression-test diff and verification script. No production server or data was used. Reproduction, test and patch preparation were AI-assisted.
