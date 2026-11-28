"""Load and validate a simulated budget export.

Shape mirrors the OCI Budgets API list response, trimmed to the fields this
gate reads. `notifications_topic` carries the OCI Notifications topic the
budget's alert rules publish to; null means no topic is wired.
"""
import json

ALERT_TYPES = ("ACTUAL", "FORECAST")
VALID_TYPES = ("ACTUAL", "FORECAST")


class ModelError(ValueError):
    pass


def _alert_rule(raw, idx, budget_name):
    if not isinstance(raw, dict):
        raise ModelError("budget '%s' alert %d is not an object"
                         % (budget_name, idx))
    threshold = raw.get("threshold_percent")
    if not isinstance(threshold, (int, float)) or not (0 < threshold <= 200):
        raise ModelError("budget '%s' alert %d needs threshold_percent "
                         "in (0, 200]" % (budget_name, idx))
    if raw.get("type") not in VALID_TYPES:
        raise ModelError("budget '%s' alert %d has unknown type %r"
                         % (budget_name, idx, raw.get("type")))
    recipients = raw.get("recipients")
    if not isinstance(recipients, list):
        raise ModelError("budget '%s' alert %d recipients must be a list"
                         % (budget_name, idx))
    return {
        "threshold_percent": float(threshold),
        "type": raw["type"],
        "recipients": [str(r) for r in recipients],
    }


def _budget(raw, idx):
    if not isinstance(raw, dict):
        raise ModelError("budget %d is not an object" % idx)
    for field in ("name", "amount", "state"):
        if field not in raw:
            raise ModelError("budget %d missing field %r" % (idx, field))
    if not isinstance(raw["amount"], (int, float)) or raw["amount"] <= 0:
        raise ModelError("budget '%s' needs a positive amount"
                         % raw.get("name", idx))
    if raw["state"] not in ("ACTIVE", "INACTIVE"):
        raise ModelError("budget '%s' has unknown state %r"
                         % (raw.get("name", idx), raw["state"]))
    rules = raw.get("alert_rules", [])
    if not isinstance(rules, list):
        raise ModelError("budget '%s' alert_rules must be a list"
                         % raw["name"])
    topic = raw.get("notifications_topic")
    if topic is not None and not isinstance(topic, str):
        raise ModelError("budget '%s' notifications_topic must be a string "
                         "or null" % raw["name"])
    return {
        "name": str(raw["name"]),
        "amount": float(raw["amount"]),
        "state": raw["state"],
        "alert_rules": [_alert_rule(a, i, raw["name"])
                        for i, a in enumerate(rules)],
        "notifications_topic": topic,
    }


def load(path):
    try:
        with open(path) as fh:
            doc = json.load(fh)
    except FileNotFoundError:
        raise ModelError("missing file: %s" % path)
    except json.JSONDecodeError as exc:
        raise ModelError("bad JSON in %s: %s" % (path, exc))
    if not isinstance(doc, dict) or not isinstance(doc.get("budgets"), list):
        raise ModelError("export needs a 'budgets' list")
    return [_budget(b, i) for i, b in enumerate(doc["budgets"])]
