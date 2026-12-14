# TablesDB Python examples — independent reproduction

The official [bulk operations document](https://github.com/appwrite/appwrite/blob/9171b643ac2b72b2a20cf16c6d27f25e7bc06d07/apps/console/src/content/docs/products/databases/tablesdb/bulk-operations/index.markdoc) contains Python snippets with inconsistent imports. The probe downloads only the pinned revision and verifies its Git blob hash before running the reviewed code.

```sh
cd repro/appwrite-python-docs
python3 -m venv .venv
. .venv/bin/activate
pip install 'appwrite==29.0.0'
curl --fail --silent --show-error --location 'https://raw.githubusercontent.com/appwrite/appwrite/9171b643ac2b72b2a20cf16c6d27f25e7bc06d07/apps/console/src/content/docs/products/databases/tablesdb/bulk-operations/index.markdoc' -o upstream.markdoc
python probe.py
```

The four failing examples are expected to raise NameError; the delete example is a positive control. The proposed corrections are applied in memory, and the actual Python SDK is exercised up to the intercepted HTTP-call boundary. No API key, live server, or real database is required. This is not evidence of bulk atomicity or live-server operation. Direct SDK version is pinned; transitive dependencies are not locked. The full upstream document is fetched at runtime, not redistributed here.

No upstream change is submitted. Appwrite's contribution process requires discussion and assignment first.
