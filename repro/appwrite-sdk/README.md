# Published SDK probes

Two focused observations, in the actual released JavaScript SDKs, not copied SDK functions.

- [#177](https://github.com/appwrite/sdk-for-web/issues/177): check the presence/absence of the singular and bulk methods on Web 30.1.0 and Node 33.0.0.
- [#197](https://github.com/appwrite/sdk-for-web/issues/197): use a deterministic fake WebSocket to observe that the public subscribe promise and onOpen signal precede application handshake/registration, including after reconnect. Acknowledgements and ordinary row events are deliberately separate.

```sh
cd repro/appwrite-sdk
npm install --ignore-scripts --no-audit --no-fund --package-lock=false
npm test
```

Node >=20. Direct SDK versions are pinned; transitive dependency resolution is not locked yet. The install requires npm registry access; the tests use no network service, no API key and no real rows. The mock is not an Appwrite server and does not establish end-to-end data loss, transaction atomicity, or a production fix. A real server integration test remains a separate gate. No upstream issue/PR is automatically posted.

## Recorded evidence

- [CI run 49193930310](https://github.com/bonjin-app/opensource-contributions/actions/runs/49193930310) — 2026-12-14, Node v24.22.3; 2 tests passed, 0 failed, 0 skipped. Commit `a3ae6bf90f8cb7b7e63ac4de36a287b8edb19630`.
- #177: API presence confirmed at runtime.
- #197: actual released SDK exercised using a mock socket. No Appwrite instance, database, or application credentials were used.
