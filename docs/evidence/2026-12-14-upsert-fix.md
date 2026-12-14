# Utopia Database #1119 — live candidate verification

[Upstream issue](https://github.com/utopia-php/database/issues/1119) · [Verified follow-up comment](https://github.com/utopia-php/database/issues/1119#issuecomment-7686998550) · [A/B CI run](https://github.com/bonjin-app/opensource-contributions/actions/runs/49208185322) · [Tested commit](https://github.com/bonjin-app/opensource-contributions/commit/d51967373dc5f485730b23115008037ca88109ad)

Appwrite 2.8.0, PostgreSQL, two independent disposable GitHub-hosted runners. Each variant used nine fresh databases/tables. The original dependency is Utopia Database 10.4.1, Git blob `f58b01846b6da5e884eaf4a207af7b4ed4389731`, verified directly inside both shipped containers. Only the candidate container received the one-condition change, producing blob `52355c7d2da14e1c2ae8ec0883e20c1a9bc89d8f`; PHP syntax check passed. No production system was modified.

| Case | Original | Candidate |
| --- | --- | --- |
| Duplicate create | 409; no writes | same |
| Missing required create | 400; no writes | same |
| Mixed upsert with a new ID-only required-field omission | 200; partial writes | 400; no writes |
| New ID-only required-field omission | 200; row absent | 400; row_invalid_structure |
| Explicit invalid integer | 400; no writes | same |
| Existing ID-only upsert | 200; total 0 | same |
| Existing identical-value upsert | 200; total 0 | same |
| Valid mixed upsert | 200; total 2 | same |
| New ID-only row with optional integer default 7 | 200; row absent | 200; total 1, count 7 |

Original: six contract matches, three mismatches. Candidate: nine contract matches, zero mismatches. Both CI jobs succeeded because the original job requires the exact known regression signatures; the original contract itself is **not** passing.

[Original job](https://github.com/bonjin-app/opensource-contributions/actions/runs/49208185322/job/151381418018) · [Candidate job](https://github.com/bonjin-app/opensource-contributions/actions/runs/49208185322/job/151381417571) · [Original artifact](https://github.com/bonjin-app/opensource-contributions/actions/runs/49208185322/artifacts/16714614239) · [Candidate artifact](https://github.com/bonjin-app/opensource-contributions/actions/runs/49208185322/artifacts/16715976157). Artifacts have limited retention.

## Candidate

```diff
-            if (! $hasChanges) {
+            if (! $hasChanges && ! $old->isEmpty()) {
```

The unchanged-row fast path should apply only to existing documents. This evidence establishes a focused PostgreSQL integration result, not a full library/adapter-suite pass. The native regression tests, review, and upstream PR remain outstanding. No fork or PR exists yet in this contribution account. The upstream issue and follow-up are published; a merge is not claimed.
