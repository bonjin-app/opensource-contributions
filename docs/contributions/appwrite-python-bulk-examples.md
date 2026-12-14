# Python TablesDB bulk-operation examples raise NameError before the request

**Status:** verified reproduction; proposed issue not submitted. GitHub issue creation attempted on 2026-12-14 and rejected with HTTP 403. No upstream PR, assignment or merge claimed.

## Evidence

[Exact upstream document](https://github.com/appwrite/appwrite/blob/9171b643ac2b72b2a20cf16c6d27f25e7bc06d07/apps/console/src/content/docs/products/databases/tablesdb/bulk-operations/index.markdoc) · Git blob `d1574894303033f068f13df8146cca59defcc835` · [CI run](https://github.com/bonjin-app/opensource-contributions/actions/runs/49194767559) · [Reproduction](../../repro/appwrite-python-docs/)

Python 3.14.4, appwrite 29.0.0. Six tests passed. The original examples were executed after a blob-hash check with the real installed Python SDK and intercepted HTTP call, using no credentials or live server.

| Example | Original behavior | Proposed correction |
| --- | --- | --- |
| [Create rows](https://github.com/appwrite/appwrite/blob/9171b643ac2b72b2a20cf16c6d27f25e7bc06d07/apps/console/src/content/docs/products/databases/tablesdb/bulk-operations/index.markdoc#L75) | NameError: appwrite | Import ID from appwrite.id; use ID.unique() |
| [Update rows](https://github.com/appwrite/appwrite/blob/9171b643ac2b72b2a20cf16c6d27f25e7bc06d07/apps/console/src/content/docs/products/databases/tablesdb/bulk-operations/index.markdoc#L170) | NameError: Query | Import Query from appwrite.query |
| [Upsert rows](https://github.com/appwrite/appwrite/blob/9171b643ac2b72b2a20cf16c6d27f25e7bc06d07/apps/console/src/content/docs/products/databases/tablesdb/bulk-operations/index.markdoc#L261) | NameError: appwrite | Use the already imported ID.unique() |
| [Delete rows](https://github.com/appwrite/appwrite/blob/9171b643ac2b72b2a20cf16c6d27f25e7bc06d07/apps/console/src/content/docs/products/databases/tablesdb/bulk-operations/index.markdoc#L354) | Reaches HTTP boundary | No change (positive control) |
| [Transaction](https://github.com/appwrite/appwrite/blob/9171b643ac2b72b2a20cf16c6d27f25e7bc06d07/apps/console/src/content/docs/products/databases/tablesdb/bulk-operations/index.markdoc#L427) | NameError: appwrite with earlier ID import available | Use ID.unique(); clarify required setup |

With corrections applied in memory, all five snippets reach the expected HTTP-call boundary; method, generated IDs, query values and transaction ID assertions pass. This is not a live-server test. The final example assumes the earlier setup, so the test provides its tablesDB object and ID import. Upstream searches did not reveal a directly matching issue or PR; search coverage is not exhaustive.

## Proposed issue text

**Title:** Python TablesDB bulk-operation examples raise NameError before the request

Four Python examples in the [TablesDB bulk operations documentation](https://appwrite.io/docs/products/databases/tablesdb/bulk-operations) reference undefined names. The create, upsert and transaction examples call `appwrite.ID.unique()`; the update example calls `Query.equal()` without its import. The upsert example already imports `ID` directly.

I ran the five examples from [the pinned documentation](https://github.com/appwrite/appwrite/blob/9171b643ac2b72b2a20cf16c6d27f25e7bc06d07/apps/console/src/content/docs/products/databases/tablesdb/bulk-operations/index.markdoc) using `appwrite==29.0.0` and Python 3.14.4. Four examples raised NameError before any HTTP request, while the delete example reached the request boundary. [Public CI evidence](https://github.com/bonjin-app/opensource-contributions/actions/runs/49194767559).

Suggested correction: import `ID` from `appwrite.id` and use `ID.unique()`; import `Query` from `appwrite.query` in the update example. With these changes applied in memory, all five snippets reach the SDK HTTP-call boundary with expected method and parameters. The six probe tests pass without credentials or network writes.

May I work on this documentation fix according to the contribution process? The reproduction and report were AI-assisted.

---

Once an issue exists and maintainers approve the direction, prepare a small documentation PR. Do not create a duplicate issue, claim an assignment, or auto-submit upstream.
