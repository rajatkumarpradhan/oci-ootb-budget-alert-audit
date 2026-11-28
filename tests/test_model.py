import json
import os
import tempfile
import unittest

from budget_audit.model import ModelError, load


def _write(payload):
    fd, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as fh:
        json.dump(payload, fh)
    return path


class TestLoad(unittest.TestCase):
    def test_load_ok(self):
        budgets = load("examples/budgets_messy.json")
        self.assertEqual(len(budgets), 4)
        self.assertEqual(budgets[0]["name"], "monthly-prod")
        self.assertEqual(len(budgets[0]["alert_rules"]), 2)

    def test_rejects_missing_file(self):
        with self.assertRaises(ModelError):
            load("/no/such.json")

    def test_rejects_bad_json(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        os.write(fd, b"{nope")
        os.close(fd)
        with self.assertRaises(ModelError):
            load(path)

    def test_rejects_missing_budgets(self):
        with self.assertRaises(ModelError):
            load(_write({"nope": []}))

    def test_rejects_bad_threshold(self):
        with self.assertRaises(ModelError):
            load(_write({"budgets": [
                {"name": "b", "amount": 100, "state": "ACTIVE",
                 "alert_rules": [{"threshold_percent": 0, "type": "ACTUAL",
                                  "recipients": []}]}]}))

    def test_rejects_unknown_alert_type(self):
        with self.assertRaises(ModelError):
            load(_write({"budgets": [
                {"name": "b", "amount": 100, "state": "ACTIVE",
                 "alert_rules": [{"threshold_percent": 80, "type": "GUESS",
                                  "recipients": []}]}]}))

    def test_rejects_bad_state(self):
        with self.assertRaises(ModelError):
            load(_write({"budgets": [
                {"name": "b", "amount": 100, "state": "PAUSED"}]}))


if __name__ == "__main__":
    unittest.main()
