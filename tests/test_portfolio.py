import copy
import unittest
from scripts.portfolio import read, REGISTRY, CANDIDATES, render, validate, normalize

class PortfolioTests(unittest.TestCase):
    def setUp(self):
        self.rows = read(REGISTRY)
        self.candidates = read(CANDIDATES)

    def test_render(self):
        page = render(self.rows, self.candidates)
        self.assertIn("appwrite/sdk-for-web/issues/177", page)
        self.assertNotIn("@@CARDS@@", page)

    def test_escape(self):
        self.rows[0]["title"] = "<script>alert(1)</script>"
        page = render(self.rows, self.candidates)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>alert(1)</script>", page)

    def test_duplicate(self):
        self.rows.append(copy.deepcopy(self.rows[0]))
        with self.assertRaises(ValueError):
            validate(self.rows, self.candidates)

    def test_merge_without_evidence(self):
        self.rows[0]["status"] = "merged"
        with self.assertRaises(ValueError):
            validate(self.rows, self.candidates)

    def test_public_only(self):
        with self.assertRaises(ValueError):
            normalize(self.rows[0], {"private": True}, {}, "2026-12-12")

    def test_own_repo(self):
        self.rows[0]["repository"] = "bonjin-app/example"
        with self.assertRaises(ValueError):
            validate(self.rows, self.candidates)

    def test_empty(self):
        self.assertIn("License-eligible merges", render([], []))

if __name__ == "__main__":
    unittest.main()
