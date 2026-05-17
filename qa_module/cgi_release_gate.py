"""Generate a CGI-style QA release gate report from synthetic evidence."""

from __future__ import annotations

import csv
import json
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path


ROOT = Path(__file__).parent
INPUT_DIR = ROOT / "sample_inputs"
EVENTS_PATH = INPUT_DIR / "replay_events.json"
DATA_PATH = INPUT_DIR / "portfolio_extract.csv"
REPORT_PATH = ROOT / "release_gate_report.md"
RUN_DATE = date(2026, 5, 16)


@dataclass(frozen=True)
class QaFinding:
    case_id: str
    layer: str
    workflow: str
    failure_class: str
    issue: str
    action: str


@dataclass(frozen=True)
class DataFinding:
    record_id: str
    check: str
    severity: str
    issue: str
    action: str


def load_events() -> list[dict[str, str]]:
    return json.loads(EVENTS_PATH.read_text(encoding="utf-8"))


def load_rows() -> list[dict[str, str]]:
    with DATA_PATH.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def classify_failure(error: str) -> tuple[str, str]:
    lowered = error.lower()
    if "missing" in lowered or "schema" in lowered:
        return "API contract regression", "Restore versioned response or align consumer contract."
    if "timeout" in lowered:
        return "Environment or dependency instability", "Review timeout, retry policy, and dependency health."
    if "mismatch" in lowered or "incorrect" in lowered:
        return "Business rule regression", "Validate trade, valuation, or holdings calculation logic."
    return "Needs triage", "Review logs and assign owner before release."


def analyze_events(events: list[dict[str, str]]) -> list[QaFinding]:
    findings: list[QaFinding] = []
    for event in events:
        if event.get("status") != "fail":
            continue
        failure_class, action = classify_failure(event.get("error", ""))
        findings.append(
            QaFinding(
                case_id=event["case_id"],
                layer=event["layer"],
                workflow=event["workflow"],
                failure_class=failure_class,
                issue=event.get("error", "Unknown failure"),
                action=action,
            )
        )
    return findings


def parse_day(value: str) -> date | None:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def market_value(row: dict[str, str]) -> float:
    try:
        return float(row.get("market_value", "0"))
    except ValueError:
        return 0.0


def analyze_rows(rows: list[dict[str, str]]) -> list[DataFinding]:
    findings: list[DataFinding] = []
    seen_ids: set[str] = set()

    for row in rows:
        record_id = row.get("position_id", "<missing>")
        if not row.get("account_id", "").strip():
            findings.append(
                DataFinding(
                    record_id=record_id,
                    check="Completeness",
                    severity="High",
                    issue="Account identifier is blank.",
                    action="Repair before downstream reconciliation or client reporting.",
                )
            )

        if record_id in seen_ids:
            findings.append(
                DataFinding(
                    record_id=record_id,
                    check="Uniqueness",
                    severity="High",
                    issue="Duplicate position identifier found.",
                    action="Confirm source correction versus duplicate extract before release.",
                )
            )
        seen_ids.add(record_id)

        value = market_value(row)
        if value <= 0:
            findings.append(
                DataFinding(
                    record_id=record_id,
                    check="Valuation validity",
                    severity="High",
                    issue=f"Market value is {value:,.2f}.",
                    action="Block publishing until valuation state is confirmed.",
                )
            )

        valuation_date = parse_day(row.get("valuation_date", ""))
        if valuation_date and valuation_date > RUN_DATE:
            findings.append(
                DataFinding(
                    record_id=record_id,
                    check="Timeliness",
                    severity="Medium",
                    issue=f"Valuation date {valuation_date.isoformat()} is after the run date.",
                    action="Review timezone, source mapping, or accidental future dating.",
                )
            )

        if row.get("source_system") not in {"aladdin", "dimension"}:
            findings.append(
                DataFinding(
                    record_id=record_id,
                    check="Lineage",
                    severity="Medium",
                    issue=f"Unexpected source system '{row.get('source_system')}'.",
                    action="Confirm approved lineage and owning team before sign-off.",
                )
            )

    return findings


def release_decision(qa_findings: list[QaFinding], data_findings: list[DataFinding]) -> tuple[str, str]:
    high_data = sum(1 for item in data_findings if item.severity == "High")
    high_risk_qa = any(item.failure_class in {"API contract regression", "Business rule regression"} for item in qa_findings)
    if high_risk_qa or high_data:
        return (
            "No-Go",
            "Block release until the contract or business-rule defects are assigned and the data-handoff issues are repaired or waived with named ownership.",
        )
    if qa_findings or data_findings:
        return (
            "Conditional Go",
            "Allow release only with compensating controls and explicit stakeholder acceptance of residual risk.",
        )
    return ("Go", "No blocking quality or data signals were found in the current evidence set.")


def render_report(
    events: list[dict[str, str]],
    qa_findings: list[QaFinding],
    rows: list[dict[str, str]],
    data_findings: list[DataFinding],
) -> str:
    decision, note = release_decision(qa_findings, data_findings)
    failure_buckets = Counter(item.failure_class for item in qa_findings)
    high_data = sum(1 for item in data_findings if item.severity == "High")
    medium_data = sum(1 for item in data_findings if item.severity == "Medium")

    lines = [
        "# CGI QA Release Gate Report",
        "",
        f"Run date: {RUN_DATE.isoformat()}",
        "",
        "## Sendable Summary",
        "",
        "This sample turns replay evidence and data-handoff checks into a release decision a CGI delivery team could actually use. The goal is not a giant framework; it is a compact, reviewable quality signal that connects test automation, data accuracy, and stakeholder communication.",
        "",
        "## Release Readout",
        "",
        f"- Decision: **{decision}**",
        f"- Replay events analyzed: {len(events)}",
        f"- QA failures: {len(qa_findings)}",
        f"- Data rows scanned: {len(rows)}",
        f"- Data findings: {len(data_findings)} ({high_data} high, {medium_data} medium)",
        "",
        f"Release note: {note}",
        "",
        "## QA Failure Summary",
        "",
        "| Case | Layer | Workflow | Failure class | Issue | Action |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    for item in qa_findings:
        lines.append(
            f"| {item.case_id} | {item.layer} | {item.workflow} | {item.failure_class} | {item.issue} | {item.action} |"
        )

    lines.extend([
        "",
        "## Failure Buckets",
        "",
        *[f"- {name}: {count}" for name, count in failure_buckets.items()],
        "",
        "## Data Handoff Findings",
        "",
        "| Severity | Record | Check | Issue | Action |",
        "| --- | --- | --- | --- | --- |",
    ])

    for item in data_findings:
        lines.append(f"| {item.severity} | {item.record_id} | {item.check} | {item.issue} | {item.action} |")

    lines.extend([
        "",
        "## Why This Matters For CGI",
        "",
        "- QA automation roles: it shows replay evidence, failure classification, and release-risk communication.",
        "- QE lead roles: it connects hands-on testing output to go/no-go decision support.",
        "- AI automation QA roles: it demonstrates a structured signal pipeline that could be extended with AI-assisted triage without hiding the evidence.",
        "- Data-aware quality roles: it keeps data accuracy checks inside the release conversation rather than treating them as a separate afterthought.",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    events = load_events()
    rows = load_rows()
    qa_findings = analyze_events(events)
    data_findings = analyze_rows(rows)
    REPORT_PATH.write_text(render_report(events, qa_findings, rows, data_findings), encoding="utf-8")
    print(
        f"Analyzed {len(events)} replay events and {len(rows)} data rows; "
        f"found {len(qa_findings)} QA failures and {len(data_findings)} data findings."
    )


if __name__ == "__main__":
    main()
