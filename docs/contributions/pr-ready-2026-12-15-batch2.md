# PR-ready candidates — 2026-12-15 (batch 2, submitted same evening)

Additional candidates prepared on 2026-12-15. These items do **not**
overlap with the four pull requests submitted earlier that day:
utopia-php/database #1123, appwrite/appwrite #17132,
ramnes/notion-sdk-py #527, cloudflare/cloudflare-python #2761.

## 1. pallets/click #3914

- Status: Reproduced, fixed, and tested (778 tests passed). Fork
  `bonjin-app/click` and branch
  `fix-3914-show-envvar-auto-prefix-error-hint` are ready.
- Blocker: pallets/click limits PR creation to collaborators, so no PR
  could be opened. Rechecked 2026-12-16: issue still open/locked, no
  duplicate upstream PR found.
- Compare: https://github.com/pallets/click/compare/main...bonjin-app:click:fix-3914-show-envvar-auto-prefix-error-hint?expand=1

## 2. appwrite/appwrite — Discord Go template

- Status: Submitted 2026-12-15 evening as
  https://github.com/appwrite/appwrite/pull/17180 (Discord Go template
  build command `''` → `go run cli/setup.go`; php -l and go vet/build
  passed locally, E2E unverified and stated in the PR body).
- Hansi review: Tier A, one finding — the pinned Go `cli/setup.go`
  ignores `resp.StatusCode`, so a rejected Discord registration can
  still report success (that script lives in appwrite/templates).

## 3. actions/github-script #732

- Status: Submitted 2026-12-15 evening as
  https://github.com/actions/github-script/pull/734 (retry-exempt
  status codes; 4 suites/35 tests passed, dist rebuilt).
- Note: repo README says contributions are not currently accepted, so
  merge is not assured.

## 4. expo/expo #55083

- Status: Draft prepared; tests not run.
- Blocker: Expo policy prohibits agent-submitted PRs. A human author
  must submit this directly.

## 5. flutter/flutter — pigeon #198308

- Status: Draft prepared.
- Blockers: fix not yet test-verified; Google CLA must be signed by a
  human.

## 6. facebook/react-native

- Status: No suitable candidate found — most candidate issues already
  have duplicate PRs.
- Blocker: Meta CLA must be signed by a human before any future
  submission.
