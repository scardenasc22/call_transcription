import json
from datetime import datetime

from .analysis import CallAnalysis


def to_json_report(transcript: str, analysis: CallAnalysis, filename: str) -> str:
    """Return a JSON string containing the full transcript and analysis."""
    report = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "source_file": filename,
        "transcript": transcript,
        "analysis": analysis.model_dump(),
    }
    return json.dumps(report, indent=2)


def to_text_report(transcript: str, analysis: CallAnalysis, filename: str) -> str:
    """Return a human-readable plain text report."""
    lines = [
        "CALL ANALYSIS REPORT",
        f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
        f"Source   : {filename}",
        "=" * 60,
        "",
        "SUMMARY",
        analysis.summary,
        "",
        "SENTIMENT",
        f"  Label : {analysis.sentiment.label.upper()}",
        f"  Score : {analysis.sentiment.score:+.2f}",
        f"  Notes : {analysis.sentiment.reasoning}",
        "",
        "RISKS",
    ]

    if not analysis.risks:
        lines.append("  No risks identified.")
    else:
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        sorted_risks = sorted(analysis.risks, key=lambda r: severity_order.get(r.severity, 99))
        for i, r in enumerate(sorted_risks, 1):
            lines += [
                f"  [{i}] {r.category} — {r.severity.upper()}",
                f"      {r.description}",
                f'      Quote: "{r.quote}"',
            ]

    lines += [
        "",
        "KEY TOPICS",
        "  " + " · ".join(analysis.key_topics),
        "",
        "=" * 60,
        "TRANSCRIPT",
        "",
        transcript,
    ]

    return "\n".join(lines)
