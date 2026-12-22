#!/usr/bin/env python3
"""Build a short company research brief from a structured company profile.

The default generator is rule based and runs offline. An optional LLM hook
(--use-llm) can rewrite the same facts into prose; it needs OPENAI_API_KEY and
is off by default.

Demonstration project for portfolio purposes. The sample company is invented.

Usage:
    python3 research_brief.py --input data/example_company.json \
        --output examples/example_brief.md
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

AUTOMATION_MAP = {
    "lead_lists_in_spreadsheet": "Lead list upkeep: dedupe and enrich the spreadsheet on a schedule instead of by hand.",
    "manual_reporting": "Reporting: pull the numbers from the source systems into one sheet or dashboard.",
    "contact_form_only": "Inbound handling: route contact-form requests into a tracked list with an owner and a reply deadline.",
    "job_post_for_admin": "Back-office load: a job ad for admin support usually means repetitive data entry is piling up.",
    "multi_site": "Multi-site data: keep product, price or stock data consistent across sites from one source.",
    "no_crm": "No CRM in place: a lightweight pipeline sheet is a cheap first step before any tool purchase.",
    "excel_exports": "Excel exports: script the recurring export and merge steps so nobody rebuilds them monthly.",
}

DISCOVERY_QUESTIONS = [
    "Who owns the lead list today, and how much time goes into keeping it current?",
    "Which exports or reports are rebuilt by hand every month?",
    "What would a wrong or duplicate contact record cost you in a campaign?",
]


def build_brief(company: dict) -> str:
    signals = [s for s, present in company.get("signals", {}).items() if present]
    opportunities = [AUTOMATION_MAP[s] for s in signals if s in AUTOMATION_MAP]
    unknown = [s for s in signals if s not in AUTOMATION_MAP]

    lines: list[str] = []
    lines.append(f"# Research brief: {company['name']}\n")
    lines.append("_Generated from a structured company profile. Every statement below is either "
                 "taken from that profile or explicitly marked as an inference._\n")

    lines.append("## Snapshot\n")
    lines.append(f"- Country: {company.get('country', 'unknown')}")
    lines.append(f"- Industry: {company.get('industry', 'unknown')}")
    lines.append(f"- Employees: {company.get('employees', 'unknown')}")
    lines.append(f"- Website: {company.get('website', 'unknown')}")
    lines.append(f"- Contact route: {company.get('contact_route', 'unknown')}\n")

    lines.append("## What the profile shows\n")
    if signals:
        for signal in signals:
            lines.append(f"- Observed signal: `{signal}`")
    else:
        lines.append("- No specific signals recorded.")
    if company.get("notes"):
        lines.append(f"- Notes: {company['notes']}")
    lines.append("")

    lines.append("## Where automation likely pays off\n")
    if opportunities:
        for item in opportunities:
            lines.append(f"- {item}")
    else:
        lines.append("- Nothing concrete yet. Needs a discovery call before proposing work.")
    lines.append("")

    lines.append("## Suggested opening\n")
    if opportunities:
        lines.append(f"Open with the {company.get('industry', 'their')} workflow, not with the tooling. "
                     f"Ask how the team handles the item above today, then offer a small, fixed-scope pilot "
                     f"(one list, one report) rather than a platform.")
    else:
        lines.append("Ask first. Without a signal there is nothing specific to open with.")
    lines.append("")

    lines.append("## Questions to verify before quoting\n")
    for question in DISCOVERY_QUESTIONS:
        lines.append(f"- {question}")
    if unknown:
        lines.append(f"- Signals recorded but not yet interpreted: {', '.join(unknown)}")
    lines.append("")

    lines.append("---\n")
    lines.append("Demonstration output. No client data was used to produce it.\n")
    return "\n".join(lines)


def rewrite_with_llm(brief: str, model: str) -> str:
    """Optional path: send the facts to an LLM for a prose rewrite."""
    import urllib.request

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise SystemExit("--use-llm needs OPENAI_API_KEY in the environment.")
    payload = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": "Rewrite the brief in plain business English. Keep every fact. "
                                          "Do not add facts that are not in the input."},
            {"role": "user", "content": brief},
        ],
    }).encode()
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        data = json.loads(response.read())
    return data["choices"][0]["message"]["content"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a company research brief.")
    parser.add_argument("--input", default="data/example_company.json")
    parser.add_argument("--output", default="examples/example_brief.md")
    parser.add_argument("--use-llm", action="store_true")
    parser.add_argument("--model", default="gpt-4o-mini")
    args = parser.parse_args()

    try:
        company = json.loads(Path(args.input).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Could not read {args.input}: {exc}", file=sys.stderr)
        return 1

    brief = build_brief(company)
    if args.use_llm:
        brief = rewrite_with_llm(brief, args.model)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(brief, encoding="utf-8")
    print(f"brief written: {args.output} ({len(brief.split())} words)")
    print("\n".join(brief.splitlines()[:12]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
