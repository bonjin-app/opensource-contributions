"""Verify actual PHPUnit results, including exact baseline failures.

A CI/setup error or skipped test is not accepted as a reproduction.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NEW_FAILURES = {
    "testUpsertIdOnlyNewRequired",
    "testUpsertIdOnlyMixedRollback",
    "testUpsertIdOnlyDefault",
}
CONTROLS = {
    "testUpsertIdOnlyExistingNoop",
    "testUpsertKeepsStoredRequired",
    "testUpsertDocumentsNoop",
    "testUpsertDocumentsNoopStillRequiresPermission",
}
EXPECTED = NEW_FAILURES | CONTROLS


def verify(path, variant, exit_code):
    cases = list(ET.parse(path).getroot().iter("testcase"))
    names = [c.attrib["name"] for c in cases]
    if len(names) != len(EXPECTED) or set(names) != EXPECTED:
        raise ValueError(f"Unexpected testcase set: {names}")
    failures = set()
    for case in cases:
        name = case.attrib["name"]
        if any(case.find(tag) is not None for tag in ("error", "skipped", "warning")):
            raise ValueError(f"Inconclusive test: {name}")
        if case.find("failure") is not None:
            failures.add(name)
            message = case.find("failure").text or ""
            expected_fragment = {
                "testUpsertIdOnlyNewRequired": "A new ID-only document must be validated",
                "testUpsertIdOnlyMixedRollback": "A missing required attribute must reject",
                "testUpsertIdOnlyDefault": "Failed asserting that 0 is identical to 1",
            }.get(name)
            if not expected_fragment or expected_fragment not in message:
                raise ValueError(f"Unexpected assertion failure: {name}")
    wanted = NEW_FAILURES if variant == "baseline" else set()
    if failures != wanted or exit_code != (1 if variant == "baseline" else 0):
        raise ValueError(f"{variant}: failures={sorted(failures)}, PHPUnit exit={exit_code}")
    return {"variant": variant, "tests": len(cases), "passed": len(cases)-len(failures),
            "expected_regressions": sorted(failures), "status": "verified"}


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[2] not in {"baseline", "candidate"}:
        raise SystemExit("Usage: verify_junit.py report.xml baseline|candidate exit-code")
    print(json.dumps(verify(Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]))))
