# QA Module

This module is the CGI-facing slice for quality engineering, QA automation, and SDET-style roles.

## Run

```bash
python3 cgi_release_gate.py
```

The command reads synthetic replay evidence plus a portfolio data extract and refreshes `release_gate_report.md`.

## Best Role Fit

- Automation Quality Analyst
- Quality Analyst
- Quality Engineering Lead
- Senior Quality Automation Tester
- Quality Analyst AI Automation
- Quality Assurance Analyst AI Automation

## Scenario

A release candidate has a small set of automated checks across API validation, regression behavior, and data handoff integrity. The QA owner needs to classify failures quickly and give delivery stakeholders a release-risk view.

## QA Matrix

| Check area | Sample evidence | Risk if failing | CGI role signal |
| --- | --- | --- | --- |
| API contract | Required fields, status codes, schema compatibility | Downstream integration breaks | Automation Quality Analyst, Quality Analyst |
| Regression flow | Replayed happy path plus known edge case | Defect escapes into client workflow | Senior Quality Automation Tester, QA SDET |
| Data handoff | Record count, null checks, duplicate guardrail | Reporting and reconciliation errors | Quality Engineering Lead, data/QA hybrid |
| Observability | Failure bucket, owner, reproducibility | Slow triage and unclear accountability | Lead QA, Quality Engineering Specialist |
| Release risk | Severity, blast radius, mitigation | Poor go/no-go decisions | Delivery-facing QA roles |

## Sample Finding

| Field | Value |
| --- | --- |
| Failure class | Contract regression |
| Trigger | `customer_id` missing in one API response after source-system migration |
| Evidence | Reproducible in replay case `RC-014`; affects downstream join to billing dataset |
| Severity | High |
| Recommended action | Block release until contract is restored or consuming system receives a versioned fallback |

## What This Proves

- I can turn test output into a useful defect packet, not just a red/green signal.
- I understand quality as both automation and communication.
- I can speak to delivery risk in a way that helps QA leads, developers, and client stakeholders align quickly.
- I can connect replay failures and data accuracy checks into one release decision instead of splitting them into separate conversations.

## Best Way To Share It

Share this module when the role emphasizes testing depth, automation, release confidence, or defect triage. Add `../delivery_brief.md` when the posting also leans on leadership, governance, or client communication.

## Included Files

- `cgi_release_gate.py`: runnable release-gate script
- `sample_inputs/replay_events.json`: synthetic API, UI, and database replay evidence
- `sample_inputs/portfolio_extract.csv`: synthetic data-handoff sample
- `release_gate_report.md`: generated report for recruiter or hiring-manager review
