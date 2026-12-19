"""Tests that run WITHOUT a real API key: the network call is replaced by a fake.
Run from the project folder:  python tests/test_generator.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import requests  # noqa: E402

import generator  # noqa: E402
from prompts import TEMPLATES, TONES, build_prompt  # noqa: E402


class FakeResponse:
    def __init__(self, status=200, payload=None):
        self.status_code, self._payload = status, payload

    def json(self):
        if self._payload is None:
            raise ValueError("no json")
        return self._payload


def fake_post(response=None, exc=None):
    def _post(*args, **kwargs):
        if exc:
            raise exc
        return response
    return _post


ok_payload = {"choices": [{"message": {"content": "  Hello world content  "}}]}
checks = []


def check(name, func):
    try:
        checks.append((name, bool(func())))
    except Exception as e:  # a test that crashes is a failed test
        print("   error:", e)
        checks.append((name, False))


def raises(func, text):
    try:
        func()
    except generator.GenerationError as e:
        return text.lower() in str(e).lower()
    return False


# ---- prompts ----
check("3 content types defined", lambda: len(TEMPLATES) == 3)
check("blog prompt contains topic and tone",
      lambda: "Python" in build_prompt("Blog post", "Python", "Funny", 300) and "witty" in build_prompt("Blog post", "Python", "Funny"))
check("caption prompt asks for hashtags", lambda: "hashtags" in build_prompt("Social media caption", "x", "Friendly"))

# ---- counts ----
check("word count", lambda: generator.count_stats("one two three")["words"] == 3)
check("char count", lambda: generator.count_stats("ab cd")["chars"] == 5)
check("char count without spaces", lambda: generator.count_stats("ab cd")["chars_no_spaces"] == 4)

# ---- validation ----
check("empty topic rejected", lambda: raises(lambda: generator.validate("Blog post", "  ", "Friendly", "k"), "topic"))
check("missing key rejected", lambda: raises(lambda: generator.validate("Blog post", "AI", "Friendly", ""), "api key"))
check("too long topic rejected", lambda: raises(lambda: generator.validate("Blog post", "a" * 3000, "Friendly", "k"), "too long"))
check("bad tone rejected", lambda: raises(lambda: generator.validate("Blog post", "AI", "Angry", "k"), "tone"))

# ---- API behaviour (faked) ----
generator.requests.post = fake_post(FakeResponse(200, ok_payload))
check("successful call returns trimmed text", lambda: generator.generate("Blog post", "AI", "Friendly", "k") == "Hello world content")
check("refine works", lambda: generator.refine("old text", "make shorter", "k") == "Hello world content")
check("empty refine instruction rejected", lambda: raises(lambda: generator.refine("old", " ", "k"), "how you want"))

for code, word in [(401, "invalid api key"), (402, "credits"), (429, "rate limit"), (503, "problems")]:
    generator.requests.post = fake_post(FakeResponse(code, {}))
    check(f"HTTP {code} gives friendly error",
          lambda w=word: raises(lambda: generator.generate("Blog post", "AI", "Friendly", "k"), w))

generator.requests.post = fake_post(exc=requests.exceptions.Timeout())
check("timeout handled", lambda: raises(lambda: generator.generate("Blog post", "AI", "Friendly", "k"), "timed out"))
generator.requests.post = fake_post(exc=requests.exceptions.ConnectionError())
check("no internet handled", lambda: raises(lambda: generator.generate("Blog post", "AI", "Friendly", "k"), "connect"))
generator.requests.post = fake_post(FakeResponse(200, {"choices": [{"message": {"content": "   "}}]}))
check("empty model answer handled", lambda: raises(lambda: generator.generate("Blog post", "AI", "Friendly", "k"), "empty"))
generator.requests.post = fake_post(FakeResponse(200, {"unexpected": 1}))
check("malformed response handled", lambda: raises(lambda: generator.generate("Blog post", "AI", "Friendly", "k"), "unexpected"))

for name, ok in checks:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
print(f"\nResult: {sum(ok for _, ok in checks)}/{len(checks)} passed")
