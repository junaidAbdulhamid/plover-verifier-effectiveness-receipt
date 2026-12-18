import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MAIN = Path(__file__).with_name("main.py")


class ReceiptTests(unittest.TestCase):
    def run_raw(self, data):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "input.json"
            p.write_text(data, encoding="utf-8")
            return subprocess.run([sys.executable, str(MAIN), str(p)],
                                  capture_output=True, text=True)

    def run_case(self, obs, exp=None):
        result = self.run_raw(json.dumps({
            "expected": {"r": {"good": "PASS", "bad": "FAIL"} if exp is None else exp},
            "observed": obs}))
        return result.returncode, json.loads(result.stdout)["rules"]

    def test_ready(self):
        self.assertEqual(self.run_case({"r": {"good": "PASS", "bad": "FAIL"}})[0], 0)

    def test_green(self):
        code, rules = self.run_case({"r": {"good": "PASS", "bad": "PASS"}})
        self.assertEqual((code, rules["r"]["signal"]), (1, "ALWAYS_GREEN_IN_FIXTURES"))

    def test_red(self):
        code, rules = self.run_case({"r": {"good": "FAIL", "bad": "FAIL"}})
        self.assertEqual((code, rules["r"]["signal"]), (1, "ALWAYS_RED_IN_FIXTURES"))

    def test_swapped(self):
        _, rules = self.run_case({"r": {"good": "FAIL", "bad": "PASS"}})
        self.assertEqual(len(rules["r"]["mismatches"]), 2)
        self.assertIsNone(rules["r"]["signal"])

    def test_wrong_fixture(self):
        code, rules = self.run_case({"r": {"good": "PASS", "obsolete": "FAIL"}})
        self.assertEqual((code, rules["r"]["missing"], rules["r"]["unexpected"]),
                         (1, ["bad"], ["obsolete"]))
        self.assertIsNone(rules["r"]["signal"])

    def test_empty_observed(self):
        self.assertEqual(self.run_case({"r": {}})[0], 1)

    def test_missing_rule(self):
        self.assertEqual(self.run_case({})[1]["r"]["missing"], ["bad", "good"])

    def test_extra_rule(self):
        self.assertEqual(self.run_case({"other": {}, "r": {"good": "PASS", "bad": "FAIL"}})[0], 1)

    def test_unbalanced_expected(self):
        self.assertEqual(self.run_case({"r": {"good": "PASS"}}, {"good": "PASS"})[0], 1)

    def test_malformed(self):
        for raw in ('{', '[]', '{"expected":{},"observed":{}}',
                    '{"expected":{"r":{"good":"PASS"}},"observed":{"r":{"good":[]}}}',
                    '{"expected":{},"expected":{},"observed":{}}',
                    "[" * 2000 + "]" * 2000):
            with self.subTest(raw=raw[:40]):
                result = self.run_raw(raw)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse(result.stdout)

    def test_committed_demo(self):
        result = subprocess.run([sys.executable, str(MAIN), str(MAIN.with_name("demo.json"))],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        rules = json.loads(result.stdout)["rules"]
        self.assertEqual(sum(r["status"] == "READY" for r in rules.values()), 1)
        self.assertEqual(len(rules), 5)
