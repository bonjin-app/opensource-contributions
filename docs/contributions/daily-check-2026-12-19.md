# Daily check 2026-12-19

## Open PRs and tracked issues

- Open PRs (8): utopia-php/database #1123, appwrite/appwrite #17180,
  appwrite/templates #532, appwrite/sdk-generator #2314,
  cloudflare/cloudflare-python #2761, actions/github-script #734,
  honojs/middleware #2340 and #2346. All still open; `updated_at` values are
  the 2026-12-18 body edits. No new human comments, reviews, CI failures, or
  merges since the 2026-12-18 check.
- Feature proposal appwrite/appwrite #17350: still open, no comments.
- Tracked issues cloudflare/workers-sdk #17579, actions/toolkit #2484 and
  #2562, drizzle-team/drizzle-orm #6764, ramnes/notion-sdk-py #278, and
  honojs/hono #5701: no new comments or assignments.
- pallets/click #3914: still open with no comments; no duplicate PR found in
  the issue thread. The prepared fork branch remains unsubmitted
  (collaborators-only restriction not re-verified in the browser this run).

## New candidate advanced: appwrite/templates Python discord-command-bot

- Screening: ramnes/notion-sdk-py #427 already has PR #429;
  honojs/middleware #2174 already has PR #2175. appwrite/templates #491's
  Python `setup.py` problems (relative import, form data) are already fixed
  on main (`from utils import throw_if_missing`, `json={...}`), and its Go
  part is covered by appwrite/appwrite #17180 and appwrite/templates #532.
- New bug found in the same template, `python/discord_command_bot/src/main.py`:
  - `context.req.body_bianary` is a typo; the runtime attribute is
    `body_binary` (used in `python/whatsapp_with_vonage` and
    `python/mcp-server` in the same repo). Every request raises
    `AttributeError` before signature verification.
  - `interaction.type` / `interaction.data.name` copy the Node.js template's
    attribute access, but the Python runtime's `req.body` is a dict (other
    Python templates use `context.req.body["prompt"]`), so this also raises
    `AttributeError`.
- Duplicate check: no open PR in appwrite/templates touches the Python
  discord template (open list checked 2026-12-19); `body_bianary` appears
  only in this template and downstream copies.
- Draft patch prepared locally (`fix.patch` in the daily work folder):
  `body_bianary` → `body_binary`, and dict-style interaction access.
  A standalone simulation (no template code executed) confirmed both
  `AttributeError`s and the fixed access pattern.
- Not submitted yet: running the cloned template code to test was blocked
  this run by an execution-risk check on the clone, so the fix still needs a
  local test run (import/compile plus a mocked-context call) before
  submission. Next step: run that test, then submit via the browser path as
  bonjin-app.
