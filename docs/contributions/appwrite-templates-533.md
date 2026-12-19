# appwrite/templates #533 — Python discord-command-bot fix

- PR: https://github.com/appwrite/templates/pull/533
- Submitted: 2026-12-19
- Status: open, awaiting maintainer review; CI awaiting maintainer approval

## What changed

In `python/discord_command_bot/src/main.py`:

- Fixed the `context.req.body_bianary` typo to `context.req.body_binary`, so the Discord signature verification reads the raw request body instead of failing on a missing attribute.
- Changed `interaction.type` / `interaction.data.name` attribute access to dict access (`interaction["type"]`, `interaction["data"]["name"]`), matching the parsed JSON body type.

## Notes

- No duplicate PR was found before submission.
- Awaiting maintainer review.
