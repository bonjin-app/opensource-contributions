"""Build the static portfolio or refresh explicitly enrolled public PRs."""
import argparse
import json
import pathlib
import re
import subprocess
from datetime import datetime, timezone, date
from html import escape

ROOT = pathlib.Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "data/pull-requests.json"
CANDIDATES = ROOT / "data/candidates.json"
OWNERS = {"bonjin-app", "uulab-official"}
LICENSES = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "MPL-2.0", "ISC", "GPL-2.0-only", "GPL-2.0-or-later", "GPL-3.0-only", "GPL-3.0-or-later", "LGPL-2.1-only", "LGPL-2.1-or-later", "LGPL-3.0-only", "LGPL-3.0-or-later", "AGPL-3.0-only", "AGPL-3.0-or-later", "Unlicense", "0BSD", "BSL-1.0"}
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
SHA = re.compile(r"[0-9a-fA-F]{40}")
STATUSES = {"merged", "closed_unmerged", "open", "draft"}

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def ident(repo, number):
    if not isinstance(repo, str) or not REPO.fullmatch(repo) or any(x in {".", ".."} for x in repo.split("/")) or type(number) is not int or number < 1:
        raise ValueError("Invalid repository or number")
    return repo.lower(), number

def validate(rows, candidates):
    seen = set()
    for r in rows:
        key = ident(r["repository"], r["number"])
        if key in seen or key[0].split("/")[0] in OWNERS or r["author"].lower() != "bonjin-app":
            raise ValueError("Duplicate, own repo, or unexpected author")
        seen.add(key)
        date.fromisoformat(r["verified_on"])
        if r["status"] not in STATUSES:
            raise ValueError("Unknown status")
        if r["status"] == "merged":
            if not r["merged_at"] or not SHA.fullmatch(r["merge_commit_sha"] or ""):
                raise ValueError("Missing merge evidence")
            datetime.fromisoformat(r["merged_at"].replace("Z", "+00:00"))
        elif r["merged_at"] or r["merge_commit_sha"]:
            raise ValueError("Non-merge has merge evidence")
    seen.clear()
    for r in candidates:
        key = ident(r["repository"], r["number"])
        ident(r["target"], 1)
        date.fromisoformat(r["checked_on"])
        if key in seen:
            raise ValueError("Duplicate candidate")
        seen.add(key)

def normalize(row, repo, pr, today):
    name, n = row["repository"], row["number"]
    ident(name, n)
    if repo.get("full_name", "").lower() != name.lower() or repo.get("private") is not False or repo.get("visibility") != "public" or repo.get("fork") is not False:
        raise ValueError("Not eligible public upstream")
    if pr.get("number") != n or pr.get("user", {}).get("login", "").lower() != row["author"].lower() or pr.get("base", {}).get("repo", {}).get("full_name", "").lower() != name.lower():
        raise ValueError("PR identity mismatch")
    merged = pr.get("merged") is True
    if pr.get("state") not in {"open", "closed"}:
        raise ValueError("Unknown upstream state")
    return dict(repository=name, number=n, author=row["author"], title=pr["title"], status="merged" if merged else "closed_unmerged" if pr["state"] == "closed" else "draft" if pr.get("draft") else "open", merged_at=pr.get("merged_at") if merged else None, merge_commit_sha=pr.get("merge_commit_sha") if merged else None, license_spdx=(repo.get("license") or {}).get("spdx_id"), verified_on=today)

def gh(path):
    return json.loads(subprocess.check_output(["gh", "api", path], text=True, timeout=30))

def refresh(rows, candidates):
    validate(rows, candidates)
    updated = []
    today = datetime.now(timezone.utc).date().isoformat()
    for row in rows:
        name, n = row["repository"], row["number"]
        updated.append(normalize(row, gh(f"repos/{name}"), gh(f"repos/{name}/pulls/{n}"), today))
    validate(updated, candidates)
    tmp = REGISTRY.with_suffix(".tmp")
    tmp.write_text(json.dumps(updated, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(REGISTRY)

def e(x):
    return escape(str(x), quote=True)

def render(rows, candidates):
    validate(rows, candidates)
    merged = [r for r in rows if r["status"] == "merged"]
    eligible = sum(r["license_spdx"] in LICENSES for r in merged)
    cards = "".join(f'<article data-status="{e(r["status"])}"><small>{e(r["status"])} · {e(r["checked_on"])}</small><h3><a href="https://github.com/{e(r["repository"])}/issues/{r["number"]}">{e(r["title"])}</a></h3><small>{e(r["repository"])} #{r["number"]}</small><p>{e(r["note"])}</p><small>Target: {e(r["target"])}</small></article>' for r in candidates)
    ledger = "".join(f'<tr><td><a href="https://github.com/{e(r["repository"])}/pull/{r["number"]}">{e(r["title"])}</a><small>{e(r["repository"])} #{r["number"]}</small></td><td>{e(r["status"])}</td><td>{e(r["license_spdx"] or "Unverified")}</td><td>{e(r["merged_at"] or "—")}<small>{e(r["merge_commit_sha"] or "—")}</small></td><td>{e(r["verified_on"])}</td></tr>' for r in rows)
    template = (ROOT / "site/template.html").read_text(encoding="utf-8")
    values = dict(OSS=str(eligible), PUBLIC=str(len(merged)), CANDIDATES=str(len(candidates)), OPEN=str(sum(r["status"] in {"open","draft"} for r in rows)), LEDGER=ledger, CARDS=cards)
    return re.sub(r"@@([A-Z]+)@@", lambda m: values[m[1]], template)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["build", "refresh"])
    args = p.parse_args()
    rows, candidates = read(REGISTRY), read(CANDIDATES)
    if args.command == "refresh":
        refresh(rows, candidates)
    else:
        page = render(rows, candidates)
        dest = ROOT / "_site"
        dest.mkdir(exist_ok=True)
        (dest / "index.html").write_text(page, encoding="utf-8")
        (dest / ".nojekyll").touch()
        print("Built", dest / "index.html")

if __name__ == "__main__":
    main()
