# Contribution workflow

One issue at a time, in this order:

1. **Pick** — Prefer projects actually used (Appwrite, Cloudflare, Notion, ...). Check license, open PRs by keyword, assignees, and contribution rules (assignment, Vouch, CLA/DCO, AI policy) before starting.
2. **Reproduce** — Smallest honest reproduction. State exactly what was executed and what was not; never claim live verification that did not happen.
3. **Draft** — Issue comment and/or PR draft in English, with AI assistance disclosed and unverified scope stated.
4. **Record** — Add `docs/contributions/<repo>-<issue>.md` and a `data/candidates.json` entry in this repository before submitting anything upstream.
5. **Submit** — Follow each repository's gate: assignment first where required, direction discussion where PRs are restricted, no competing PR when someone already claimed the issue.
6. **Follow up** — Check replies daily. When a maintainer confirms direction or assigns the issue, prepare the patch with regression tests, verify, and open the PR from a fork branch.
7. **Close the loop** — Update the candidate note with comment/PR URLs, review outcomes, and merge status. A merge counts only with upstream confirmation and SHA.

Rules that never bend: no mass submissions, no duplicate PRs, no secrets in code/chat/records, no signing legal agreements for someone else, honest reproduction scope.
