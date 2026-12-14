# drizzle-team/drizzle-orm #6764 — reproduction and draft

- Issue: https://github.com/drizzle-team/drizzle-orm/issues/6764
- Title: [BUG]: drizzle-kit pull (SQLite) drops a column-level UNIQUE when the declared type has precision and scale, e.g. `DECIMAL(10,2) UNIQUE`
- Checked: 2026-12-14. Open, `bug`, no assignee, no linked closing PR. Reported against drizzle-orm/drizzle-kit 1.0.0-rc.6. The relevant code (`drizzle-kit/src/dialects/sqlite/grammar.ts`) exists on the `beta` branch (`fc08ea06`), not `main`.
- Status: research only. No comment or PR submitted. **Another contributor (mia03ther) claimed the work on 2026-12-04; no PR from them was found as of 2026-12-14. Ask before competing.**

## Diagnosis

`parseSqliteDdl` splits the CREATE TABLE body with `tableBody.split(',')`, so `amount DECIMAL(10,2) UNIQUE` becomes `amount DECIMAL(10` and `2) UNIQUE`, and the inline-UNIQUE regex matches neither fragment. `VARCHAR(40)` survives because it has no comma. A commenter confirmed the same root cause and widened the scope:

- Any comma inside a column definition loses inline UNIQUE the same way (`INTEGER DEFAULT (strftime('%s','now')) UNIQUE`, `TEXT DEFAULT 'a,b' UNIQUE`).
- A named inline PK on such a column loses its name (`pk.name: null`).
- `parseSqliteFks` splits the same way: `amount DECIMAL(10,2) REFERENCES p(x)` parses with `fromColumns: ["2"]`.
- Patching in a paren/quote-aware top-level splitter restored all three uniques in their pull test.

## Duplicate PR check (2026-12-14)

No open PR referencing #6764, `parseSqliteDdl`, `parseSqliteFks`, or a top-level sqlite splitter was found; no PR by the claiming contributor. One keyword hit, #6776 "rc7" (internal release PR into `beta`), does not mention #6764 in its body excerpt, but it is a large release PR, so recheck whether it already contains this fix before starting.

## Contribution gate

Apache-2.0. CONTRIBUTING requires approval from all core contributors, PR titles like `[SQLite-kit]: <subject>`, detailed description, and tests for bug fixes. **All commits must be signed.** CLA/DCO requirements were not confirmed; no AI policy was found. Disclose AI assistance. Target branch is `beta`, not `main`.

## Reproduction scope

- Done: unit-level reproduction of the splitting logic with a standalone script (repository code was not executed). Naive `split(',')` loses inline UNIQUE for `DECIMAL(10,2)`, `TEXT DEFAULT 'a,b'`, and `INTEGER DEFAULT (strftime('%s','now'))`; a paren/quote-aware top-level splitter restores all three while `VARCHAR(40) UNIQUE` works either way.
- Not done: actual `drizzle-kit pull` E2E on rc.6 or a beta build. No claim of live E2E reproduction is made.

## Fix candidates

- A (matches the issue discussion): replace both `split(',')` calls with a shared paren/quote-aware top-level splitter. Must also handle SQL quote escapes (`''`, `""`) and bracket-quoted identifiers; the splitter sketched in the issue does not handle `''`, so `DEFAULT 'a''b,c'` would still break.
- B (not recommended): relax only the UNIQUE regex. Leaves FK `fromColumns` and PK-name loss unfixed.

## Tests needed

`DECIMAL(10,2) UNIQUE` / `DECIMAL(10, 2) UNIQUE` / `DECIMAL(10,2) DEFAULT 1.50 UNIQUE`; comma defaults `'a,b'`, `(strftime('%s','now'))`, escaped `'a''b,c'`; named inline PK name preserved; inline FK `fromColumns: ["amount"]`; no regression for `VARCHAR(40) UNIQUE`, table-level `UNIQUE(a, b)`, composite PK/FK.

## Draft issue comment (not posted)

> Hi @mia03ther, are you still working on this? I traced it to the same naive `split(',')` in `parseSqliteDdl`/`parseSqliteFks` and reproduced the splitting behavior in isolation: `amount DECIMAL(10,2) UNIQUE`, `label TEXT DEFAULT 'a,b' UNIQUE`, and `created INTEGER DEFAULT (strftime('%s','now')) UNIQUE` all lose their inline UNIQUE with the naive split, and a paren/quote-aware top-level splitter restores all three. I have not run the full `drizzle-kit pull` E2E yet.
>
> If you're still on it, happy to leave it to you — one edge case worth covering either way is the SQL quote escape (`DEFAULT 'a''b,c'`), which a simple quote-toggle splitter would still break on. If you've moved on, I can prepare a PR against `beta` with the shared splitter plus regression tests. AI assisted this analysis; I reviewed the code paths myself.

## Draft PR (not submitted; use only if the claim is released)

Title: `[SQLite-kit] Fix pull dropping inline UNIQUE/FK/PK name when column definition contains a comma`

- Problem: `parseSqliteDdl`/`parseSqliteFks` split the CREATE TABLE body on every comma, so `DECIMAL(10,2) UNIQUE` loses its UNIQUE, named inline PKs lose their name, and inline FKs parse `fromColumns: ["2"]`. Fixes #6764.
- Change: shared paren/quote-aware top-level splitter (handles `''`/`""` escapes and bracket-quoted identifiers), used by both parsers.
- Tests: regression cases above; existing sqlite kit tests pass.
- Disclosure: AI assisted; author reviewed the diff and test results.
