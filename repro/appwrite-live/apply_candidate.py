"""Apply exactly the reviewed candidate to a blob-verified shipped dependency.

Only a temporary copy is modified. The baseline is an identical copy of the
original. Never run this script against a production installation.
"""
import hashlib
import json
import sys
from pathlib import Path

ORIGINAL_BLOB = "f58b01846b6da5e884eaf4a207af7b4ed4389731"
OLD = (b"            if (! $hasChanges) {\n"
       b"                // If not updating a single attribute and the document is the same as the old one, skip it\n"
       b"                unset($documents[$key]);")
NEW = OLD.replace(b"if (! $hasChanges)", b"if (! $hasChanges && ! $old->isEmpty())", 1)


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def main():
    if len(sys.argv) != 4 or sys.argv[3] not in {"baseline", "candidate"}:
        raise SystemExit("Usage: apply_candidate.py original.php checked.php baseline|candidate")
    source, output = map(Path, sys.argv[1:3])
    if source.resolve() == output.resolve():
        raise ValueError("Refusing in-place modification")
    variant = sys.argv[3]
    raw = source.read_bytes()
    if blob(raw) != ORIGINAL_BLOB or raw.count(OLD) != 1:
        raise ValueError("Shipped library is not the exact reviewed blob")
    checked = raw.replace(OLD, NEW, 1) if variant == "candidate" else raw
    output.write_bytes(checked)
    print(json.dumps({"variant": variant, "original_blob": blob(raw),
                      "checked_blob": blob(checked), "one_guard_changed": variant == "candidate"}))


if __name__ == "__main__":
    main()
