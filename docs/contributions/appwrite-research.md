# Appwrite research log — 2026-12-12

## Bulk API documentation discrepancy

The [announcement FAQ](https://github.com/appwrite/appwrite/blob/main/apps/console/src/content/blog/posts/announcing-bulk-api.markdoc) describes partial row success and retrying only failed rows, whereas the [TablesDB bulk documentation](https://appwrite.io/docs/products/databases/tablesdb/bulk-operations#atomic-behavior) states all-or-nothing semantics. The upstream ErrorMessages.php test expects a request-level 409 on a batch with an existing ID. That alone does not prove rollback across every adapter.

Proposed first code/documentation PR: align FAQ with the intended contract after maintainers confirm adapter/version exceptions. A draft patch and mock probe exist in the earlier local archive. No upstream issue or PR has been created; the prior issue creation attempt returned 403. Reproduce a valid+invalid batch on an isolated disposable project, check whether the valid row exists after failure, and clean up the fixture. Do not use production data.

## Live bulk upsert follow-up

The discrepancy is now supported by a specific live-server observation rather than a generic documentation claim. [Utopia Database issue #1119](https://github.com/utopia-php/database/issues/1119) was successfully filed by bonjin-app. See the [two-run verification record](../evidence/2026-12-14-live-bulk.md). Do not change the FAQ to a universal atomicity claim while this behavior remains unresolved.

## Realtime subscription acknowledgement

Issue: https://github.com/appwrite/sdk-for-web/issues/197

The Web SDK at commit [04b7b3468f22ae979819534114d38b2d4b93cad4](https://github.com/appwrite/sdk-for-web/commit/04b7b3468f22ae979819534114d38b2d4b93cad4) handles connected/error/event/pong, not subscribe response frames. The server [Subscribe handler](https://github.com/appwrite/appwrite/blob/main/src/Appwrite/Realtime/Message/Handlers/Subscribe.php) returns named subscription IDs after registration. Direct PR #198 was closed without merge; generated SDK changes belong in [sdk-generator](https://github.com/appwrite/sdk-generator).

Previous local fixture executed three extracted methods against mock state (9 tests). On 2026-12-14, a new [published SDK CI probe](https://github.com/bonjin-app/opensource-contributions/actions/runs/49193930310) ran the real Web SDK 30.1.0 with a deterministic mock WebSocket: subscribe resolves before the application handshake; the same timing boundary appears on reconnect; row event delivery resumes after registration and stops after unsubscribe. This is stronger than extracted-method testing, but it is still not a live server test and does not independently prove missed data on a real Appwrite instance. Next: agree on the public API with maintainers, then test named acknowledgements, acknowledgement before wait registration, concurrent batches, reconnect epochs, unsubscribe, timeout and error. No readiness guarantee or patch is claimed yet.

## Other projects

The candidate registry tracks duplicate checks and deferred issues; no new upstream merge is claimed. Prefer useful reviews/reproductions over competing PRs.
