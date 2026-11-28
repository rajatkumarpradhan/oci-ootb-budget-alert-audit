# oci-ootb-budget-alert-audit

**Category: OOTB (built-in OCI services) project.** This is the built-in half
of the daily pair: it is wired from named OCI services rather than being a
novel standalone idea.

## Built-in OCI services wired

- **OCI Budgets** - budgets with ACTUAL and FORECAST alert rules.
- **OCI Notifications** - the topic (and email subscription) that alert rules
  publish to.

## Custom code vs native configuration

- **Custom code** (`budget_audit/`): the compliance gate itself - loading a
  budget export and applying the BAA rules below. Pure Python, no OCI SDK.
- **Native configuration** (`terraform/main.tf`): the service wiring - a
  Notifications topic, an email subscription, a budget and its alert rules
  via the Oracle Terraform provider. **Template only: NOT plan/apply
  validated, no live resources were created.**

## What the gate checks

- **BAA001 (CRITICAL)** - active budget with no alert rules (or none that
  fire on spend).
- **BAA002 (HIGH)** - first ACTUAL threshold is 100% or higher: no early
  warning before the budget is blown.
- **BAA003 (MEDIUM)** - no FORECAST alert: projected overrun never signalled.
- **BAA004 (HIGH)** - an alert rule with no recipients: the notification
  goes nowhere.
- **BAA005 (MEDIUM)** - alert rules exist but no Notifications topic is wired.

## Honest limits

- Inputs are **simulated exports** mirroring the Budgets API list shape, cut
  to the fields the gate reads. Nothing calls a live tenancy.
- INACTIVE budgets are skipped.
- `terraform/main.tf` is a configuration sketch of the intended wiring, not
  validated infrastructure.

## Layout

```
budget_audit/  model.py (loading/validation) rules.py (BAA001-005) cli.py
examples/      budgets_messy.json (gate fails) / budgets_clean.json (passes)
tests/         22 unit tests (model, rules, cli)
terraform/     main.tf - TEMPLATE ONLY
```

## Run

```
python -m budget_audit run-all examples/budgets_messy.json
# 5 findings, exit 2
python -m budget_audit run-all examples/budgets_clean.json
# clean, exit 0
```

Exit codes: 0 = compliant; 2 = CRITICAL/HIGH finding; 3 = usage/input error.

## Test

```
python -m unittest discover -s tests
# Ran 22 tests - OK
```

CI runs the same commands on Python 3.10-3.12 and replays both demo gates.
