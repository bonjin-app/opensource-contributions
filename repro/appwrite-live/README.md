# Appwrite live bulk atomicity reproduction

Status: experimental integration test, not yet a verified upstream finding. The [bulk documentation](https://appwrite.io/docs/products/databases/tablesdb/bulk-operations#atomic-behavior) describes all-or-nothing batches; the announcement FAQ has historically described partial results. This probe exercises the server contract rather than relying on documentation alone.

The GitHub Actions workflow provisions a disposable Appwrite **2.8.0** PostgreSQL stack via the released installer, generates a new account/project/key and synthetic table, then checks real HTTP outcomes. It verifies a successful bulk create, a duplicate-ID batch, a required-field validation failure, and an upsert involving both an existing and a new row. It reads every candidate row and verifies the original and control rows after each failure. It stops on contradictory evidence rather than continuing with corrupted fixtures.

The test uses no production endpoint, repository secrets, customer data, or existing Appwrite project. It is restricted to fresh GitHub-hosted Linux runners, loopback ports, bounded setup/test times and cleanup of that disposable Compose project. Docker tags are version-pinned but not digest-pinned. Only the PostgreSQL adapter is in scope. Realtime live-server testing remains a separate task. Run the workflow through GitHub Actions; do not execute the installer/cleanup on a production Docker host.

Inspect the live workflow's result and logs before claiming an integration pass. Installer/network/fixture failures are inconclusive, not evidence of a database bug. No automatic issue or PR submission is performed.
