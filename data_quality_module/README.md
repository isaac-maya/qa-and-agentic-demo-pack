# Data Quality Module

This module adapts the standalone Data Quality / Analytics Kit for CGI data, governance, and QA/data hybrid roles.

## Best Role Fit

- Data AI Strategy and Governance Consultant
- Intermediate Data Engineering Specialist
- AI Automation Engineer Data Products
- Senior Data Analyst
- QA/data hybrid roles with handoff-validation responsibility

## Included Controls

| Control | Purpose | Stakeholder value |
| --- | --- | --- |
| Required fields | Ensure records are usable | Prevents broken joins and incomplete reports |
| Duplicate keys | Protect primary-key integrity | Avoids inflated totals and audit issues |
| Amount validity | Catch impossible values | Keeps revenue and operational metrics credible |
| Outlier detection | Flag unusual but possible values | Forces review before a number becomes a narrative |
| Source allowlist | Confirm lineage | Makes data ownership visible |
| Future-date guardrail | Catch time parsing or entry mistakes | Protects dashboard trust |

## Sample Business Summary

The dataset is usable for QA and remediation planning, but not ready for executive reporting. The high-priority issues are duplicate record IDs, one blank customer identifier, and non-positive transaction amounts. A medium-priority review is needed for one high-value outlier and one unapproved source system.

## CGI Role Mapping

- Data AI Strategy and Governance Consultant: quality gates, remediation ownership, governance language.
- Intermediate Data Engineering Specialist: validation checks and pipeline-readiness evidence.
- AI Automation Engineer Data Products: automated data-product checks and operational reporting.
- Quality Analyst / QA Automation roles: data handoff validation and defect communication.

## Related Standalone Artifact

See `../../data_quality_kit/` for the runnable version with `sample_dataset.csv`, `data_quality_checks.py`, and generated `quality_report.md`.

## Best Way To Share It

Share this module when the posting values data trust, governance, reporting readiness, or operational visibility into pipeline issues. Add `../delivery_brief.md` when the role also includes consulting, cross-team coordination, or stakeholder-facing remediation work.
