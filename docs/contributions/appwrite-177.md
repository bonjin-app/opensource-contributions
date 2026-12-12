# Appwrite Web SDK #177 — first contribution

Status: **source-verified, reply prepared; not published**. Checked 2026-12-12. External comment creation returned HTTP 403 even after this personal portfolio was connected.

Issue: https://github.com/appwrite/sdk-for-web/issues/177

## Evidence

- [Bulk operations guide](https://appwrite.io/docs/products/databases/tablesdb/bulk-operations): bulk operations are intentionally server-side only.
- [Web SDK](https://github.com/appwrite/sdk-for-web/blob/main/src/services/tables-db.ts#L1165): `upsertRow()`, not `upsertRows()`.
- [Node SDK](https://github.com/appwrite/sdk-for-node/blob/main/src/services/tables-db.ts#L11049): `upsertRows()`.
- [Server route](https://github.com/appwrite/appwrite/blob/main/src/Appwrite/Platform/Modules/Databases/Http/TablesDB/Tables/Rows/Bulk/Upsert.php): SDK metadata restricts access to ADMIN/KEY.

No live server test was run for this reply. This is a usage clarification, not a code fix or merged PR.

## Proposed reply (human review before posting)

`upsertRows()` is intentionally unavailable in the Web SDK. The [bulk operations guide](https://appwrite.io/docs/products/databases/tablesdb/bulk-operations) explains that bulk writes are restricted to server-side SDKs.

The Web SDK exposes `upsertRow()` (singular), while `node-appwrite` exposes both `upsertRow()` and `upsertRows()`.

For bulk writes, use a trusted backend or an Appwrite Function with `node-appwrite`. Authenticate the caller, authorize the requested rows, validate and rate-limit input, and keep the API key server-side. For individual client writes, use `upsertRow()` under the user's normal permissions; multiple separate calls do not provide an atomic bulk operation.

I checked the SDK source and documentation with AI assistance, but have not tested a live Appwrite instance.
