# Open Source Contributions

Independent, evidence-based upstream engineering journal by [@bonjin-app](https://github.com/bonjin-app).

[Portfolio (GitHub Pages, when enabled)](https://bonjin-app.github.io/opensource-contributions/) · [Policy](docs/policy.md) · [Appwrite first contribution](docs/contributions/appwrite-177.md) · [Research](docs/contributions/appwrite-research.md) · [Mobile Builds RFC draft](docs/appwrite-mobile-builds-rfc.md)

## Current state

- Verified historical public merge: 1 (license not identified; not counted as an OSS merge).
- Licensed upstream PR closed unmerged: 1.
- Verified upstream issue filed: [utopia-php/database #1119](https://github.com/utopia-php/database/issues/1119) (open, authored by bonjin-app; not a merge).
- Tracked issues: 15, including the filed report. Other candidates remain research.
- First priority: [#1119](https://github.com/utopia-php/database/issues/1119) — one-condition candidate passed all nine live PostgreSQL contract cases; [upstream follow-up published](https://github.com/utopia-php/database/issues/1119#issuecomment-7686998550). Native regression patches prepared; [native CI](https://github.com/bonjin-app/opensource-contributions/actions/runs/49217801978) started. [PR draft](docs/contributions/utopia-1119-pr-draft.md). PR and review remain outstanding.

## Local development

Requires Python 3.10+ and optionally authenticated GitHub CLI.

```sh
python3 -m unittest discover -s tests -v
python3 scripts/portfolio.py build
python3 -m http.server 8000 --directory _site
```

Run `python3 scripts/portfolio.py refresh` to verify only explicitly enrolled public PRs using read-only `gh api` requests; review and commit the resulting JSON if desired. Never enroll private/employer/own repositories. Candidates are manually curated. No automated upstream submissions.

## Appwrite SDK reproduction

The [published SDK probes](repro/appwrite-sdk/) run the installed Web/Node packages in CI. They distinguish API availability and mock-socket timing from live-server verification. No production credentials or upstream writes are used. [2026-12-14 verified run (2/2)](https://github.com/bonjin-app/opensource-contributions/actions/runs/49193930310).

## Additional verified Appwrite finding

[Python bulk-operation documentation examples](docs/contributions/appwrite-python-bulk-examples.md): four original examples raise NameError; all five examples with proposed corrections reach the intercepted HTTP boundary using the real Python SDK 29.0.0. [6/6 tests passed](https://github.com/bonjin-app/opensource-contributions/actions/runs/49194767559). External issue creation denied (403), not submitted.

## Live Appwrite / Utopia Database finding

Appwrite 2.8.0 + PostgreSQL: two independent live runs reproduced a new ID-only row being silently skipped on bulk upsert. The expanded suite ran seven isolated cases, with five contract matches and two confirmed mismatches. [Upstream issue #1119](https://github.com/utopia-php/database/issues/1119) · [Live evidence](https://github.com/bonjin-app/opensource-contributions/actions/runs/49207226989) · [Technical analysis](docs/evidence/2026-12-14-live-bulk.md).

## Verified candidate for Utopia Database #1119

[Live A/B evidence](docs/evidence/2026-12-14-upsert-fix.md): stock 6/9 contract matches, candidate 9/9. The same shipped library blob was checked in both variants. [CI run](https://github.com/bonjin-app/opensource-contributions/actions/runs/49208185322) · [Official follow-up](https://github.com/utopia-php/database/issues/1119#issuecomment-7686998550). No upstream patch merge yet.

## GitHub Pages

Choose **Settings → Pages → Source: GitHub Actions** once, then run **Actions → Publish portfolio**. The workflow checks, refreshes and builds the site; daily refresh does not write back to main. No API key reaches the browser. GitHub administrators must enable Pages; this repository does not claim a deployment until a successful run is verified. While disabled, the workflow still refreshes evidence and saves a downloadable static preview artifact; actual deployment is skipped explicitly.

This is not an official Appwrite or Expo project. Maintainers decide whether to accept and merge contributions.
