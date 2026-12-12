# Appwrite Mobile Builds — independent RFC working draft

Status: not submitted; not an accepted Appwrite feature. This is an outline of the longer local RFC, to be refined with maintainers.

## Problem statement

Self-hosted Appwrite users may need to build native Android/iOS applications, sign and release them, and deliver compatible JavaScript updates without maintaining a separate CI/CD control plane. Appwrite already offers deployment primitives, but a native mobile build requires platform-specific workers and a different artifact lifecycle.

## Proposed direction, subject to design approval

- Linux control plane: authenticated job API, durable queue, leases, audit events, artifacts, logs and environment separation.
- Linux worker: Android Gradle builds, Expo export, JS/asset OTA for iOS and Android; no Apple compiler required for compatible updates.
- External macOS worker: outbound-only connection, capability advertisement, Xcode/CocoaPods and isolated signing; no inbound port.
- OTA: Expo Updates v1 protocol, matching platform/runtime version, immutable hashed assets, signed manifests, rollback and channel isolation. Native changes require a new binary. First binary must contain the chosen update URL/trust configuration.
- Security: scoped runner credentials, short-lived signing access, trusted repositories only, isolated workspaces and no production keys in untrusted PR jobs.
- Start with Linux-only export and a signed update consumed by an installed test app. Then add Android builds, external macOS and actual IPA build, store submissions and UI.
- Acceptance gates: wrong runtime rejected; invalid signature rejected; offline fallback; reconnect/lease/cancel idempotency; no secret in logs; no claim of native build until physical-device verification.

Follow the [Appwrite RFC process](https://github.com/appwrite/rfc) and request feedback on the problem statement before designing or implementing upstream. The existing Flora project is a possible separate proof-of-concept, not an Appwrite integration.
