"""Asserts the shape of the last request the test server received.

Usage: python3 test/expect.py <output dir> key=value ...
A key is "authorization", "content_type", "method", "path" or "fields.<name>"; the value "-" means absent.
key^=value checks that the actual value starts with value.
"""

import json
import sys
from pathlib import Path

request = json.loads((Path(sys.argv[1]) / "last-request.json").read_text())
failed = False
for pair in sys.argv[2:]:
    key, expected = pair.split("=", 1)
    prefix = key.endswith("^")
    key = key.rstrip("^")
    actual = request["fields"].get(key[7:]) if key.startswith("fields.") else request.get(key)
    if expected == "-":
        expected = None
    if (actual is None or not actual.startswith(expected)) if prefix else actual != expected:
        print(f"FAIL {key}: expected {expected!r}, got {actual!r}")
        failed = True
    else:
        print(f"ok   {key} = {actual!r}")
sys.exit(1 if failed else 0)
