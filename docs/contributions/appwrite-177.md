# Appwrite Web SDK #177 — first contribution

Status: **published SDKs verified in CI, reply prepared; not published**. Checked 2026-12-14. External comment creation returned HTTP 403 again after the real SDK verification. No upstream comment was posted.

Issue: https://github.com/appwrite/sdk-for-web/issues/177

## Evidence

- [Bulk operations guide](https://appwrite.io/docs/products/databases/tablesdb/bulk-operations): bulk operations are intentionally server-side only.
- [Web SDK](https://github.com/appwrite/sdk-for-web/blob/main/src/services/tables-db.ts#L1165): `upsertRow()`, not `upsertRows()`.
- [Node SDK](https://github.com/appwrite/sdk-for-node/blob/main/src/services/tables-db.ts#L11049): `upsertRows()`.
- [Server route](https://github.com/appwrite/appwrite/blob/main/src/Appwrite/Platform/Modules/Databases/Http/TablesDB/Tables/Rows/Bulk/Upsert.php): SDK metadata restricts access to ADMIN/KEY.

On 2026-12-14, Node 24.22.3 executed [the published SDK probes](https://github.com/bonjin-app/opensource-contributions/actions/runs/49193930310) successfully (2/2 tests). The #177 probe verifies both SDKs expose the singular method and only the server SDK exposes the bulk methods. No live server test was run. This is a usage clarification, not a code fix or merged PR.

## Proposed reply (human review before posting)

[Copy-ready reply](appwrite-177-reply.md)

After reviewing the content, the account owner may use the normal GitHub UI or authenticated CLI:

```sh
gh issue comment 177 --repo appwrite/sdk-for-web --body-file docs/contributions/appwrite-177-reply.md
```

Check that no equivalent answer has appeared since the last review before posting. Do not run this automatically.
