# Daily check 2026-12-20

## Changes since the 2026-12-19 check

- honojs/middleware #2340 and #2346: hono-kun[bot], posting on behalf of
  @yusukebe, commented on 2026-12-19 that both look good to merge (async hook
  now awaited; new tests fail on main and pass with the fix; patch changeset
  correct). #2340 CI ran and codecov checks passed; #2346 still has no check
  runs. Both remain open awaiting a maintainer merge.
- appwrite/templates #533 (submitted 2026-12-19): the appwrite[bot] review
  requested changes the same day — `body_binary` is a string in the Python
  context, so `verify_key` needs it encoded (same pattern as
  `python/whatsapp_with_vonage`). Applied on 2026-12-20 as commit c063b34
  (`context.req.body_binary.encode()`), replied in the review thread, thread
  resolved. PR open, 2 commits, no conflicts; the bot's changes-requested
  state remains until re-review.
- appwrite/appwrite #17180: upstream replaced the template config in
  `function.php` with a loader reading `function.json`, which put the PR in a
  conflict state. Resolved on 2026-12-20 by merging main (3566068) and moving
  the same one-line change into `app/config/templates/function.json`
  (71ee30b): the go/discord-command-bot entry now has
  `"commands": "go run cli/setup.go"`. Diff is back to 1 file, +1/-1; a
  comment explaining the move was posted on the PR.

## No change

- Open PRs utopia-php/database #1123, appwrite/templates #532,
  appwrite/sdk-generator #2314, cloudflare/cloudflare-python #2761, and
  actions/github-script #734: still open, no new comments, reviews, CI
  failures, or merges. actions/github-script still states contributions are
  not currently accepted.
- Feature proposal appwrite/appwrite #17350: still open, no comments.
- Tracked issues cloudflare/workers-sdk #17579, actions/toolkit #2484 and
  #2562, drizzle-team/drizzle-orm #6764, ramnes/notion-sdk-py #278, and
  honojs/hono #5701: no new comments or assignments.
- pallets/click #3914: no duplicate PR among the 7 open PRs; the compare
  page still shows the collaborators-only restriction, so the prepared fork
  branch stays unsubmitted.

Totals unchanged: merged 2, awaiting review 9, submitted 12. No new candidate
advanced today; the review follow-ups above took the slot.
