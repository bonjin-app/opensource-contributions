"""Reproduce undefined names in pinned official TablesDB Python examples.

Only reviewed, blob-hash-pinned code is executed; the SDK HTTP boundary is
replaced by a sentinel so no Appwrite network requests or real writes occur.
"""
import argparse
import hashlib
import importlib.metadata
import json
import pathlib
import re
import unittest
from unittest.mock import patch

from appwrite.client import Client
from appwrite.services.tables_db import TablesDB

COMMIT = "9171b643ac2b72b2a20cf16c6d27f25e7bc06d07"
BLOB = "d1574894303033f068f13df8146cca59defcc835"
VERSION = "29.0.0"
PATH = "apps/console/src/content/docs/products/databases/tablesdb/bulk-operations/index.markdoc"
SOURCE = pathlib.Path(__file__).with_name("upstream.markdoc")


class CapturedRequest(Exception):
    def __init__(self, method, path, headers, params):
        self.method, self.path, self.headers, self.params = method, path, headers, params


def capture(self, method, path="", headers=None, params=None, response_type="json"):
    raise CapturedRequest(method, path, headers, params)


def read_snippets():
    raw = SOURCE.read_bytes()
    actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if actual != BLOB:
        raise ValueError("Upstream blob differs from reviewed fixture: " + actual)
    doc = raw.decode("utf-8")
    snippets = re.findall(r"```server-python\n(.*?)\n```", doc, flags=re.S)
    if len(snippets) != 5:
        raise ValueError("Unexpected number of snippets")
    return snippets


def suggest(snippet, index):
    """Minimal hypothetical corrections for evaluation only, not an upstream patch."""
    if index == 0:
        snippet = "from appwrite.id import ID\n" + snippet
    if index == 1:
        snippet = "from appwrite.query import Query\n" + snippet
    if index in (0, 2, 4):
        snippet = snippet.replace("appwrite.ID.unique()", "ID.unique()")
    return snippet


def run(snippet, index):
    # The final transaction example is a continuation of earlier setup.
    # Explicitly supply that context (including the documented ID import).
    scope = {}
    if index == 4:
        from appwrite.id import ID
        scope.update(tablesDB=TablesDB(Client()), ID=ID)
    with patch.object(Client, "call", capture):
        # Defense in depth: block the SDK's requests transport even if code
        # unexpectedly bypasses Client.call.
        with patch("requests.sessions.Session.request", side_effect=AssertionError("Unexpected network access")):
            exec(compile(snippet, f"{PATH}#python-{index+1}", "exec"), scope)


class Examples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if importlib.metadata.version("appwrite") != VERSION:
            raise RuntimeError("Unexpected installed SDK version")
        cls.snippets = read_snippets()

    def test_original_create_undefined_appwrite(self):
        with self.assertRaisesRegex(NameError, "name 'appwrite' is not defined"):
            run(self.snippets[0], 0)

    def test_original_update_undefined_query(self):
        with self.assertRaisesRegex(NameError, "name 'Query' is not defined"):
            run(self.snippets[1], 1)

    def test_original_upsert_undefined_appwrite(self):
        with self.assertRaisesRegex(NameError, "name 'appwrite' is not defined"):
            run(self.snippets[2], 2)

    def test_original_delete_control(self):
        with self.assertRaises(CapturedRequest) as ctx:
            run(self.snippets[3], 3)
        self.assertEqual(ctx.exception.method.lower(), "delete")
        self.assertEqual(json.loads(ctx.exception.params["queries"][0])["attribute"], "status")

    def test_original_transaction_undefined_appwrite(self):
        with self.assertRaisesRegex(NameError, "name 'appwrite' is not defined"):
            run(self.snippets[4], 4)

    def test_proposed_corrections_reach_sdk_http_boundary(self):
        for i, (snippet, method) in enumerate(zip(self.snippets, ["post", "patch", "put", "delete", "post"])):
            with self.subTest(example=i+1):
                with self.assertRaises(CapturedRequest) as ctx:
                    run(suggest(snippet, i), i)
                request = ctx.exception
                self.assertEqual(request.method.lower(), method)
                self.assertTrue(request.path.startswith("/tablesdb/"))
                self.assertTrue(request.path.endswith("/rows"))
                if i in (0, 2, 4):
                    ids = [row["$id"] for row in request.params["rows"]]
                    self.assertEqual(len(ids), 2)
                    self.assertEqual(len(set(ids)), 2)
                    self.assertTrue(all(isinstance(v, str) and v for v in ids))
                    if i == 2:
                        self.assertEqual(ids[1], "row-id-2")
                if i in (1, 3):
                    query = json.loads(request.params["queries"][0])
                    self.assertEqual(query["method"], "equal")
                    self.assertEqual(query["attribute"], "status")
                    self.assertEqual(query["values"], ["draft" if i == 1 else "archived"])
                if i == 4:
                    self.assertEqual(request.params["transactionId"], "<TRANSACTION_ID>")


if __name__ == "__main__":
    unittest.main(verbosity=2)
