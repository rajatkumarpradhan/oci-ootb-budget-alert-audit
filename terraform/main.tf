# TEMPLATE ONLY - NOT plan/apply validated. No live OCI resources were created.
# Shows the built-in OCI services this audit checks configurations of:
# OCI Budgets (budget + alert rules) publishing to an OCI Notifications topic.

variable "compartment_ocid" { type = string }

resource "oci_ons_notification_topic" "budget_alerts" {
  compartment_id = var.compartment_ocid
  name           = "budget-alerts"
}

resource "oci_ons_subscription" "finops_email" {
  compartment_id = var.compartment_ocid
  topic_id       = oci_ons_notification_topic.budget_alerts.id
  protocol       = "EMAIL"
  endpoint       = "finops@example.com"
}

resource "oci_budget_budget" "monthly_prod" {
  compartment_id = var.compartment_ocid
  amount         = 500
  reset_period   = "MONTHLY"
  target_type    = "COMPARTMENT"
  targets        = [var.compartment_ocid]
}

resource "oci_budget_alert_rule" "actual_80" {
  budget_id      = oci_budget_budget.monthly_prod.id
  threshold      = 80
  threshold_type = "PERCENTAGE"
  type           = "ACTUAL"
  recipients     = "finops@example.com"
}

resource "oci_budget_alert_rule" "forecast_95" {
  budget_id      = oci_budget_budget.monthly_prod.id
  threshold      = 95
  threshold_type = "PERCENTAGE"
  type           = "FORECAST"
  recipients     = "finops@example.com"
}
