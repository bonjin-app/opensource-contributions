"""Real Appwrite 2.8.0 bulk-write contract check on a disposable hosted runner."""
import json
import os
import secrets
import time
import urllib.error
import urllib.request
from http.cookies import SimpleCookie
from pathlib import Path

ENDPOINT = "http://localhost:18080/v1"
EXPECTED = "2.8.0"
RESULT = Path(__file__).with_name("result.json")
CONSOLE = {"X-Appwrite-Project": "console"}
SCOPES = ["databases.read", "databases.write", "tables.read", "tables.write",
          "columns.read", "columns.write", "rows.read", "rows.write"]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())


def guard():
    if (os.environ.get("GITHUB_ACTIONS") != "true"
            or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted"
            or os.environ.get("APPWRITE_DISPOSABLE_TEST") != "yes"):
        raise RuntimeError("Only an explicitly enabled disposable GitHub-hosted runner is permitted")


def call(method, path, headers=None, payload=None):
    if not path.startswith("/") or path.startswith("//") or any(c in path for c in "\r\n"):
        raise ValueError("Invalid local API path")
    hdr = {"Content-Type": "application/json", "Origin": "http://localhost:18080"}
    hdr.update(headers or {})
    req = urllib.request.Request(ENDPOINT + path, method=method, headers=hdr,
                                 data=None if payload is None else json.dumps(payload).encode())
    try:
        response = HTTP.open(req, timeout=15)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        raw = response.read(1024 * 1024)
        try:
            body = json.loads(raw) if raw else {}
        except (ValueError, UnicodeError):
            body = {}
        return response.code, body, response.headers


def expect(label, response, allowed):
    code, body, headers = response
    if code not in allowed:
        # Never print response bodies, sessions, secrets or authorization headers.
        raise RuntimeError(f"{label}: unexpected HTTP {code}, type={body.get('type', 'unknown')}")
    return body, headers


def wait_ready():
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        try:
            code, body, _ = call("GET", "/health/version")
            if code == 200 and body.get("version"):
                if body["version"] != EXPECTED:
                    raise RuntimeError("Unexpected Appwrite version: " + body["version"])
                return body["version"]
        except (OSError, urllib.error.URLError):
            pass
        time.sleep(3)
    raise RuntimeError("Appwrite readiness timed out")


def uid():
    return "r" + secrets.token_hex(9)


def bootstrap():
    email = uid() + "@example.com"
    password = secrets.token_urlsafe(32)
    expect("console account", call("POST", "/account", CONSOLE, {
        "userId": uid(), "email": email, "password": password, "name": "Disposable CI owner"
    }), {201})
    _, headers = expect("console login", call("POST", "/account/sessions/email", CONSOLE,
                              {"email": email, "password": password}), {201})
    cookies = SimpleCookie()
    for value in headers.get_all("Set-Cookie", []):
        cookies.load(value)
    if "a_session_console" in cookies:
        session = cookies["a_session_console"].value
    else:
        fallback = json.loads(headers.get("X-Fallback-Cookies", "{}"))
        session = fallback.get("a_session_console")
    if not session:
        raise RuntimeError("No console session cookie")
    console = dict(CONSOLE, Cookie="a_session_console=" + session)
    team, _ = expect("organization", call("POST", "/teams", console,
                     {"teamId": uid(), "name": "Disposable CI"}), {200, 201})
    project, _ = expect("project", call("POST", "/projects", console, {
        "projectId": uid(), "name": "Bulk atomicity reproduction",
        "teamId": team["$id"], "region": "default"
    }), {201})
    key, _ = expect("API key", call("POST", f"/projects/{project['$id']}/keys", console, {
        "keyId": uid(), "name": "Disposable bulk probe", "scopes": SCOPES
    }), {201})
    return {"X-Appwrite-Project": project["$id"], "X-Appwrite-Key": key["secret"]}


def create_fixture(auth, defaulted=False):
    db, table = uid(), uid()
    expect("database", call("POST", "/tablesdb", auth, {"databaseId": db, "name": "Repro"}), {201})
    table_path = f"/tablesdb/{db}/tables/{table}"
    expect("table", call("POST", f"/tablesdb/{db}/tables", auth, {
        "tableId": table, "name": "Repro", "rowSecurity": True
    }), {201})
    expect("integer column", call("POST", table_path + "/columns/integer", auth,
           ({"key": "count", "required": False, "default": 7} if defaulted else
            {"key": "count", "required": True})), {201, 202})
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        body, _ = expect("column status", call("GET", table_path + "/columns/count", auth), {200})
        status = body.get("status")
        if status == "available":
            return table_path + "/rows"
        if status in {"failed", "stuck", "deleting"}:
            raise RuntimeError("Column provisioning failed: " + status)
        time.sleep(1)
    raise RuntimeError("Column provisioning timed out")


def read_row(path, auth, ident):
    status, body, _ = call("GET", path + "/" + ident, auth)
    if status == 404 and body.get("type") == "row_not_found":
        return None
    if status != 200 or body.get("$id") != ident or "count" not in body:
        raise RuntimeError(f"Unverified row lookup: HTTP {status}, type={body.get('type', 'unknown')}")
    if type(body["count"]) is not int:
        raise RuntimeError("Stored row has unexpected count type; cannot infer absence")
    return body["count"]


def run_cases(auth, report):
    # Each case uses a fresh database and table. The contract expectation is
    # identical in both variants. Known baseline mismatches must match exact
    # observations, not merely an arbitrary failure.
    cases = [
        ("create_duplicate_existing", "POST", lambda e, n, bad: [
            {"$id": n, "count": 30}, {"$id": e, "count": 99}], 409, 10, [None], None, None, False),
        ("create_missing_required", "POST", lambda e, n, bad: [
            {"$id": n, "count": 40}, {"$id": bad}], 400, 10, [None, None], None, None, False),
        ("upsert_missing_required", "PUT", lambda e, n, bad: [
            {"$id": e, "count": 99}, {"$id": n, "count": 50}, {"$id": bad}], 400, 10, [None, None], None, None, False),
        ("upsert_new_id_only", "PUT", lambda e, n, bad: [{"$id": n}], 400, 10, [None], None, None, False),
        ("upsert_explicit_wrong_type", "PUT", lambda e, n, bad: [
            {"$id": e, "count": 99}, {"$id": n, "count": 50}, {"$id": bad, "count": "not-an-integer"}], 400, 10, [None, None], None, None, False),
        ("upsert_existing_id_only", "PUT", lambda e, n, bad: [{"$id": e}], 200, 10, [], 0, [], False),
        ("upsert_existing_same_value", "PUT", lambda e, n, bad: [{"$id": e, "count": 10}], 200, 10, [], 0, [], False),
        ("upsert_valid", "PUT", lambda e, n, bad: [
            {"$id": e, "count": 99}, {"$id": n, "count": 50}], 200, 99, [50], 2, ["existing", "new_1"], False),
        ("upsert_new_id_only_with_default", "PUT", lambda e, n, bad: [{"$id": n}], 200, 10, [7], 1, ["new_1"], True),
    ]
    for name, method, rows, expected, expected_existing, expected_new, total, labels_expected, defaulted in cases:
        path = create_fixture(auth, defaulted=defaulted)
        existing, control = uid(), uid()
        baseline = [{"$id": existing, "count": 10}, {"$id": control, "count": 20}]
        expect("positive control bulk create", call("POST", path, auth, {"rows": baseline}), {201})
        if read_row(path, auth, existing) != 10 or read_row(path, auth, control) != 20:
            raise RuntimeError("Positive control rows missing")
        request_rows = rows(existing, uid(), uid())
        new_ids = [r["$id"] for r in request_rows if r["$id"] != existing]
        if any(read_row(path, auth, ident) is not None for ident in new_ids):
            raise RuntimeError("Fixture collision")
        code, body, _ = call(method, path, auth, {"rows": request_rows})
        observed = [read_row(path, auth, ident) for ident in new_ids]
        original = read_row(path, auth, existing)
        control_value = read_row(path, auth, control)
        labels = {existing: "existing", **{ident: "new_" + str(i + 1) for i, ident in enumerate(new_ids)}}
        returned = body.get("rows")
        returned_labels = ([labels.get(row.get("$id"), "unexpected") for row in returned]
                           if isinstance(returned, list) else None)
        status_ok = code == expected if expected >= 400 else code in {200, 201}
        error_expected = "row_already_exists" if expected == 409 else "row_invalid_structure" if expected == 400 else None
        result = {"case": name, "http_status": code, "expected_status": expected,
                  "error_type": body.get("type"), "response_total": body.get("total"),
                  "response_rows": returned_labels, "new_rows": observed,
                  "existing_value": original, "control_value": control_value}
        result["contract_observed"] = (
            status_ok and body.get("type") == error_expected and observed == expected_new
            and original == expected_existing and control_value == 20
            and body.get("total") == total
            and (sorted(returned_labels) if returned_labels is not None else None)
                == (sorted(labels_expected) if labels_expected is not None else None)
        )
        report["cases"].append(result)
        print(json.dumps(result), flush=True)

    bad = {r["case"]: r for r in report["cases"] if not r["contract_observed"]}
    report["contract_matches"] = len(cases) - len(bad)
    report["contract_mismatches"] = sorted(bad)
    if report["variant"] == "baseline":
        expected_bad = {
            "upsert_missing_required": (200, 2, ["existing", "new_1"], [50, None], 99),
            "upsert_new_id_only": (200, 0, [], [None], 10),
            "upsert_new_id_only_with_default": (200, 0, [], [None], 10),
        }
        def fingerprint(row):
            return (row["http_status"], row["response_total"], sorted(row["response_rows"] or []),
                    row["new_rows"], row["existing_value"])
        if set(bad) == set(expected_bad) and all(
            fingerprint(bad[name]) == expected
            and bad[name]["error_type"] is None and bad[name]["control_value"] == 20
            and bad[name]["response_rows"] is not None
            for name, expected in expected_bad.items()
        ):
            report["status"] = "known_regression_reproduced"
            print("Baseline: exact regression signatures reproduced; contract is NOT passing.", flush=True)
            return
        report["status"] = "unexpected_baseline"
        raise RuntimeError("Baseline did not match the exact known signatures")
    if bad:
        report["status"] = "contract_mismatch"
        raise RuntimeError("Candidate did not satisfy the complete contract")
    report["status"] = "candidate_contract_passed"
    print("Candidate: all contract cases passed.", flush=True)


def main():
    guard()
    variant = os.environ.get("PROBE_VARIANT")
    if variant not in {"baseline", "candidate"}:
        raise RuntimeError("Explicit baseline or candidate variant required")
    report = {"version": None, "adapter": "postgresql", "variant": variant,
              "status": "incomplete", "cases": []}
    try:
        report["version"] = wait_ready()
        auth = bootstrap()
        run_cases(auth, report)
    finally:
        RESULT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
