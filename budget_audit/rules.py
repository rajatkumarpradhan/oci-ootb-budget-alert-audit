"""BAA rules over a budget export (simulated OCI Budgets + Notifications)."""

SEV_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}


class Finding:
    def __init__(self, rule, severity, message):
        self.rule = rule
        self.severity = severity
        self.message = message

    def line(self):
        return "[%-8s] %s %s" % (self.severity, self.rule, self.message)


def audit(budgets):
    findings = []
    active = [b for b in budgets if b["state"] == "ACTIVE"]

    for b in active:
        rules = b["alert_rules"]
        if not rules:
            findings.append(Finding("BAA001", "CRITICAL",
                "active budget '%s' (amount %.0f) has no alert rules; spend "
                "can pass 100%% with nobody told" % (b["name"], b["amount"])))
            continue
        actual_thresholds = sorted(r["threshold_percent"] for r in rules
                                   if r["type"] == "ACTUAL")
        has_forecast = any(r["type"] == "FORECAST" for r in rules)
        if not actual_thresholds and not has_forecast:
            findings.append(Finding("BAA001", "CRITICAL",
                "active budget '%s' has alert rules but none fire on spend"
                % b["name"]))
        if actual_thresholds and min(actual_thresholds) >= 100.0:
            findings.append(Finding("BAA002", "HIGH",
                "budget '%s' first ACTUAL alert fires at %.0f%%; there is no "
                "early-warning threshold below 100%%"
                % (b["name"], min(actual_thresholds))))
        if not has_forecast:
            findings.append(Finding("BAA003", "MEDIUM",
                "budget '%s' has no FORECAST alert; projected overrun is "
                "never signalled" % b["name"]))
        for r in rules:
            if not r["recipients"]:
                findings.append(Finding("BAA004", "HIGH",
                    "budget '%s' %s alert at %.0f%% has no recipients; the "
                    "notification goes nowhere"
                    % (b["name"], r["type"], r["threshold_percent"])))
        if rules and b["notifications_topic"] is None:
            findings.append(Finding("BAA005", "MEDIUM",
                "budget '%s' has alert rules but no Notifications topic "
                "wired; alerts cannot be delivered" % b["name"]))

    order = lambda f: SEV_ORDER.get(f.severity, 9)
    return sorted(findings, key=order)
