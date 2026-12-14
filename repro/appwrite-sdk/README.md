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
