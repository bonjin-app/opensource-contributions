# ramnes/notion-sdk-py #278 — example comparison and async draft

- Issue: https://github.com/ramnes/notion-sdk-py/issues/278
- Title: Replicate notion-sdk-js examples
- Checked: 2026-12-14. Open, `documentation`, `help wanted`, and
  `good first issue`; no assignee.
- Status: research and local draft only. No comment or PR submitted.
  No live Notion API call was made.

## Finding

There is no remaining non-overlapping cookbook example to port.

Seven cookbook examples already have Python versions in `examples/`:
`database_email_update`, `generate_random_data`, `intro_to_notion_api`,
`notion_github_sync`, `notion_task_github_pr_sync`,
`parse_text_from_any_block_type`, and `web_form_with_fastapi`
(the Python counterpart of `web-form-with-express`).

The eighth, `query-large-data-sources`, is already covered by open
PR #517. Its description likewise says it was the only cookbook example
without a Python version. The other open PRs checked (#352, #369, #376,
#390, #426, and #429) do not port another example; #369 adds related
large-data-source helpers rather than an example.

## Local draft

Instead of duplicating a cookbook port, I drafted a standalone async
companion to `parse_text_from_any_block_type`. Code search found the
FastAPI web form as the only existing `AsyncClient` example, so a small
non-web async pagination example is the remaining gap.

The draft uses `AsyncClient` and `async_iterate_paginated_api`, follows
the existing optional-dotenv and interactive-input conventions, extracts
plain text from common block shapes, and recursively prints child blocks
with indentation. It does not recurse into child databases.

## Verification

- `python3 -m py_compile` passed on Python 3.12.3.
- The module was imported with a stubbed `notion_client`.
- A fake async `blocks.children.list` verified two-page pagination,
  recursive child output, image caption/file URL handling, and
  non-recursion into a child database.
- Not done: live Notion API testing, testing against an installed SDK,
  the repository test suite, pre-commit, coverage, or ruff (unavailable
  in the local environment).

## Contribution notes

The repository is MIT-licensed. Its contributing guide asks for a feature
branch from `main`, development dependencies in a virtual environment,
pre-commit hooks, passing `pytest`, and 100% coverage. No CLA, DCO, or
AI-policy requirement was found in the repository search; that remains
unconfirmed rather than absent. Disclose AI assistance if submitting.

## Recommendation

Do not open another cookbook-port PR. If #517 merges, #278 may be ready
to close. The async draft should only be proposed after asking the
maintainer whether a separate async example is wanted. A draft issue
comment asking that question was prepared but not posted.
