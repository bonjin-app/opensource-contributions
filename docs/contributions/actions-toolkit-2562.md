# actions/toolkit #2562 — analysis and draft

- Issue: https://github.com/actions/toolkit/issues/2562
- Title: Windows cache restore turns a directory junction into a file symlink when the target is extracted later
- Checked: 2026-12-14. Open, `bug`, no assignee, one comment. No open PR resolving it was found by issue-number and keyword search (`2562`, `winsymlinks`, `junction`, `symlink tar`); recheck before starting. PR #2379 (opt-in BSD tar on Windows) may bypass it but does not fix it.
- Status: research only. No comment or PR submitted.

## Summary

On Windows, `@actions/cache` restore can turn a directory junction (or directory symlink) into a file symlink when the link appears in the archive before its target. Tar exits 0; resolving the restored directory later fails with WinError 5. Reported from Ruff CI via setup-uv (junction `cpython-3.10` -> `cpython-3.10.22`) and pnpm 12's global virtual store relative directory symlinks. A comment reports the same archive extracts correctly without `-P`.

## Code path

`packages/cache/src/internal/tar.ts` (main `0c3a9c3`): create uses `--posix -cf ... -P -C <workspace> --files-from manifest.txt` with the manifest in caller order (no sorting); extract uses `-xf ... -P -C <workspace>`; every tar command forces `MSYS=winsymlinks:nativestrict`; Windows prefers Git for Windows MSYS GNU tar.

## Mechanism

Tar symlink entries (typeflag `2`) do not record whether the target is a directory. Windows file symlinks and directory symlinks/junctions are distinct reparse points, so MSYS must classify at extraction time. If the target has not been extracted yet, it creates a file symlink, and extracting the target later does not repair it. Why `-P` changes the outcome is MSYS-internal and not confirmed here.

## Reproduction scope

- Done on Linux: built an archive with the symlink before its target using `tar --posix -cPf`; confirmed entry order and typeflags (`alias` type `2` with no directory marker, `target/` type `5`). Extraction on Linux works because Linux symlinks do not distinguish file vs directory.
- Not done: Windows reproduction (junction, MSYS tar, WinError 5) and live `@actions/cache` save/restore. Windows results above are quoted from the issue and comment.

## Contribution gate

The README states the repo is not taking contributions right now; discuss direction on the issue before any PR. License MIT; CLA/DCO/AI policy not confirmed. Disclose AI assistance.

## Fix candidates

- A: post-extract repair — recreate file symlinks whose targets are directories as directory links. Independent of tar behavior; needs entry listing and Windows-only code.
- B: two-pass extraction (non-links first, links last). Needs manual entry filtering; performance review for large caches.
- C: sort manifest so directories precede links. Helps ordering but cannot cover targets outside the archive; auxiliary only.
- D: drop `-P` on extract if the comment report holds. Smallest change but risks absolute-path restore; needs a Windows `-P` x winsymlinks-mode matrix first.
- E: wider BSD tar use (#2379) as a bypass, pending its own symlink verification.

Recommended order: confirm the Windows matrix first; if D is unsafe, A as the main fix with C auxiliary.

## Draft issue comment (not posted)

> I traced the restore path in `packages/cache/src/internal/tar.ts`: extract runs MSYS GNU tar with `-P` and forces `MSYS=winsymlinks:nativestrict`, and `createTar` writes the manifest in caller order without sorting. The tar symlink entry itself does not record whether the target is a directory, so when the link is extracted before its target, MSYS has nothing to classify it as a directory link and creates a file symlink; extracting the target afterwards does not repair it.
>
> I verified the archive entry order/typeflags on Linux, but I have not reproduced the Windows failure myself. Before proposing a patch, would maintainers prefer (a) a Windows matrix check of `-P` on/off and winsymlinks modes first, or (b) a post-extract repair pass that recreates file symlinks whose targets are directories? AI assisted this analysis; I reviewed the code paths myself.
