# cloudflare/workers-sdk #17579 — reproduction and draft

- Issue: https://github.com/cloudflare/workers-sdk/issues/17579
- Title: workflows: --local commands cannot find Workflows running in cf dev
- Checked: 2026-12-14. Open, `bug`, no assignee. No open PR resolving it was found by issue-number and keyword search; recheck before starting.
- Status: research only. No comment or PR submitted.

## Diagnosis

The cause is a storage-scope mismatch, confirmed by a maintainer comment on 2026-12-11:

- `cf workflows ... --local` enables shared storage and advertises a `storageScope`.
- `cf dev` through `@cloudflare/vite-plugin` does not set `unsafeEnableSharedStorage`, so the dev session registers without a scope.
- Workflows aggregation uses `sharedStorageOnly: true`, so it only returns peers advertising the same scope and misses the dev session.

Code checked on workers-sdk main `4bdaacb4`: Miniflare local-explorer workflows/aggregation, Miniflare candidate registration, and Vite plugin Miniflare options (no shared-storage opt-in).

## Reproduction scope

- Done: unit-level reproduction of the peer-filter logic. A dev peer without scope is invisible (`[]`); advertising the scope makes it discoverable; a different project scope remains excluded.
- Not done: full `cf dev` + `cf workflows --local` E2E. The cf CLI is a separate repository and the full build was not run. No claim of live E2E reproduction is made.

## Contribution gate

workers-sdk uses Vouch: PRs from unregistered contributors are auto-closed, and `bonjin-app` was not found in `.github/VOUCHED.td`. Discuss direction on the issue before opening a PR. License: MIT/Apache-2.0 dual. CLA/DCO requirements were not confirmed. Disclose AI assistance.

## Fix candidates

- A (matches maintainer direction): Vite plugin opts into shared storage when persistent state is enabled, with an isolated persistence path. Needs review of owner-election side effects and `persistState: false` behavior.
- B: Miniflare advertises scope on worker entries without shared storage. Design change; needs maintainer confirmation.
- Rejected: name-based inference with synthetic storage candidates (cloudflare/cf#873); maintainer said this will not ship.

## Draft issue comment (not posted)

> I traced this to the storage-scope mismatch described above and reproduced the peer-filter behavior in isolation: a dev peer registered without a `storageScope` is invisible to `sharedStorageOnly` aggregation, while advertising the same scope makes it discoverable and other project scopes stay excluded. I have not run the full `cf dev` + `cf workflows --local` E2E yet.
>
> Would the preferred direction be for `@cloudflare/vite-plugin` to opt into shared storage when persistent state is enabled (with an isolated persistence path), or should Miniflare advertise scope separately from shared-storage candidacy? Happy to prepare a focused patch and regression test once the direction is confirmed. AI assisted this analysis; I reviewed the code paths myself.
