import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bridgely import deck as D  # noqa: E402


class FakeInput:
    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        return lambda *a, **k: self.calls.append((name, a))


class DeckTest(unittest.TestCase):
    def test_default_deck_is_clean(self):
        d = D.default_deck("tr")
        self.assertEqual(D.sanitize(d, d)["pages"][0]["name"], "Genel")
        for p in d["pages"]:
            for b in p["buttons"]:
                self.assertIn(b["icon"], D.ICONS, b["label"])
                self.assertTrue(b["actions"])

    def test_phone_cannot_add_commands(self):
        current = {"pages": [{"id": "p", "name": "x", "buttons": [
            {"id": "b1", "label": "ok", "icon": "bolt", "color": "#0a84ff",
             "actions": [{"type": "command", "cmd": "echo hi"}]}]}]}
        phone = {"pages": [{"id": "p", "name": "x", "buttons": [
            {"id": "b1", "label": "ok", "icon": "bolt", "color": "#0a84ff",
             "actions": [{"type": "command", "cmd": "echo hi"}]},
            {"id": "b2", "label": "evil", "icon": "nope", "color": "red",
             "actions": [{"type": "command", "cmd": "format c:"}, {"type": "keys", "keys": ["ctrl", "c"]},
                         {"type": "wait", "ms": 99999}, {"type": "bogus"}]}]}]}
        out = D.sanitize(phone, current)
        b1, b2 = out["pages"][0]["buttons"]
        self.assertEqual(b1["actions"], [{"type": "command", "cmd": "echo hi"}])  # kept: the PC wrote it
        self.assertEqual([a["type"] for a in b2["actions"]], ["keys", "wait"])
        self.assertEqual(b2["actions"][1]["ms"], 10000)
        self.assertEqual(b2["icon"], "bolt")
        self.assertEqual(b2["color"], D.COLORS[0])

    def test_pc_may_write_commands(self):
        d = {"pages": [{"name": "x", "buttons": [{"label": "c", "actions": [{"type": "command", "cmd": "calc"}]}]}]}
        self.assertEqual(D.sanitize(d, None, allow_commands=True)["pages"][0]["buttons"][0]["actions"][0]["cmd"], "calc")

    def test_limits(self):
        d = {"pages": [{"name": "p" * 100, "buttons": [{"label": "x"}] * 200}] * 40}
        out = D.sanitize(d)
        self.assertEqual(len(out["pages"]), D.MAX_PAGES)
        self.assertEqual(len(out["pages"][0]["buttons"]), D.MAX_BUTTONS)
        self.assertEqual(len(out["pages"][0]["name"]), 24)
        self.assertEqual(D.sanitize({"pages": "junk"})["pages"][0]["buttons"], [])

    def test_runner(self):
        fake = FakeInput()
        allowed = {"input", "media"}
        clips = []
        r = D.Runner(fake, lambda p: p in allowed, clips.append, lambda a: True)
        btn = {"actions": [{"type": "keys", "keys": ["ctrl", "c"]}, {"type": "text", "text": "merhaba"},
                           {"type": "media", "key": "play"}]}
        self.assertIsNone(r.run(btn))
        time.sleep(0.4)
        self.assertEqual([c[0] for c in fake.calls], ["combo", "type_text", "media"])
        self.assertEqual(r.run({"actions": [{"type": "power", "key": "lock"}]}), "power")

    def test_find(self):
        d = D.default_deck("en")
        b = d["pages"][1]["buttons"][0]
        self.assertIs(D.find_button(d, b["id"]), b)
        self.assertIsNone(D.find_button(d, "nope"))


if __name__ == "__main__":
    unittest.main()
