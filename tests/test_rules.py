import unittest

from budget_audit.model import load
from budget_audit.rules import audit


class TestMessy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.findings = audit(load("examples/budgets_messy.json"))

    def _rule(self, rule):
        return [f for f in self.findings if f.rule == rule]

    def test_no_alert_rules_is_critical(self):
        f = self._rule("BAA001")
        self.assertEqual(len(f), 1)
        self.assertIn("sandbox-spend", f[0].message)

    def test_no_early_warning_is_high(self):
        f = self._rule("BAA002")
        self.assertEqual(len(f), 1)
        self.assertIn("monthly-prod", f[0].message)

    def test_empty_recipients_is_high(self):
        f = self._rule("BAA004")
        self.assertEqual(len(f), 1)
        self.assertIn("FORECAST", f[0].message)

    def test_missing_forecast_is_medium(self):
        f = self._rule("BAA003")
        self.assertEqual(len(f), 1)
        self.assertIn("data-platform", f[0].message)

    def test_missing_topic_is_medium(self):
        f = self._rule("BAA005")
        self.assertEqual(len(f), 1)

    def test_inactive_budget_skipped(self):
        self.assertFalse(any("legacy-2024" in f.message
                             for f in self.findings))

    def test_sorted_critical_first(self):
        order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
        keys = [order[f.severity] for f in self.findings]
        self.assertEqual(keys, sorted(keys))

    def test_total_count(self):
        self.assertEqual(len(self.findings), 5)


class TestBoundaries(unittest.TestCase):
    def test_early_warning_boundary_clean(self):
        budgets = load("examples/budgets_clean.json")
        self.assertEqual(audit(budgets), [])

    def test_threshold_99_is_early_warning(self):
        findings = audit([{
            "name": "b", "amount": 100.0, "state": "ACTIVE",
            "alert_rules": [
                {"threshold_percent": 99.0, "type": "ACTUAL",
                 "recipients": ["x@example.com"]},
                {"threshold_percent": 95.0, "type": "FORECAST",
                 "recipients": ["x@example.com"]}],
            "notifications_topic": "t"}])
        self.assertEqual(findings, [])


class TestClean(unittest.TestCase):
    def test_clean_export_has_no_findings(self):
        self.assertEqual(audit(load("examples/budgets_clean.json")), [])


if __name__ == "__main__":
    unittest.main()
