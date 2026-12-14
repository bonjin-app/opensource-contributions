The missing `upsertRows()` method is intentional: [Appwrite's bulk operations guide](https://appwrite.io/docs/products/databases/tablesdb/bulk-operations) describes bulk writes as server-side only.

I also checked the installed, released packages (`appwrite@30.1.0` and `node-appwrite@33.0.0`) in a [small public CI reproduction](https://github.com/bonjin-app/opensource-contributions/actions/runs/49193930310). Both expose `upsertRow()`; only the Node SDK exposes `upsertRows()` and the other bulk methods. The probe checks method availability without contacting a live Appwrite server.

For individual client writes, use `upsertRow()` with normal user permissions. For bulk writes, call a trusted backend or Appwrite Function using `node-appwrite`, with caller authorization, input validation, and appropriate rate limits. Keep API keys server-side. Repeated individual requests are not equivalent to an atomic bulk operation.

Source and test preparation were AI-assisted.
