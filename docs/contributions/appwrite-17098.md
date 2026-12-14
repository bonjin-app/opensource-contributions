# appwrite/appwrite #17098 — Developer/Admin missing `public` scope

- Issue: https://github.com/appwrite/appwrite/issues/17098 (filed by bonjin-app, 2026-12-14, open, Backlog, no comments or assignee yet)
- Checked against main `5af154c`. Research and draft only; no comment or PR submitted.

## Finding

Admin and Developer both receive only the `$admins` scope set in
`app/config/roles.php`, which omits `public`. Owner merges `$member`
(including `public`), and guests hold `public`. In the console admin
branch of `app/controllers/shared/api.php` (base scopes
`teams.read`/`projects.read` plus role scopes), Developer and Admin
therefore get `401 general_unauthorized_scope` on every public-scope
endpoint, including `GET /v1/functions/runtimes`,
`GET /v1/functions/templates`, function/site frameworks and templates,
and the console project/organization scope lists. Member-only scopes
missing from `$admins` are exactly `public`, `home`, `console`,
`account`, and `projects.read` (the last is restored by the base
scopes).

No open PR resolving this was found. PR #15156 ("let API keys call
public-scope endpoints") was merged on 2026-11-02 and fixed the API-key
path by appending `public` to key scopes; the console-role path was
left unchanged, which is this issue.

## Reproduction scope

Local simulation only: parsed `roles.php`, applied the api.php admin
scope assembly, and checked the catalog endpoints. Developer/Admin:
401; Owner/Guest: OK; Developer does hold `functions.read/write`. No
live Appwrite stack was run, and the issue itself notes fresh-install
reproduction is still outstanding.

## Fix candidates

- **(a) Add `'public'` to `$admins` (recommended).** One line, fixes
  Admin and Developer and all catalog/console endpoints. Guests
  already hold `public`, so nothing widens beyond unauthenticated
  reach; webhook/callback signature and token checks are unaffected.
  Mirrors #15156.
- (b) Change endpoint scopes to `functions.read`: breaks guests and
  API keys without that scope (SDK/CLI catalog flows). The array form
  `['public', 'functions.read']` matches the deployment-download
  precedent but must be repeated per endpoint and regresses with each
  new public endpoint.
- (c) Merge `$member` into Developer: also grants `home`/`console`/
  `account` in admin mode and leaves Admin broken. Not recommended.

## Contribution notes

BSD-3-Clause. CONTRIBUTING requires assignment first (issue comment
plus a Discord maintainers thread) and rejects unsolicited PRs; branch
naming `fix-17098-...`. AI assistance is allowed with the author
owning and reviewing the PR. No CLA/DCO requirement was found. A full
English PR draft (title `fix(roles): grant public scope to admin and
developer roles`, with AI disclosure and a Developer-member e2e test
plan) is prepared locally, to use after assignment.
