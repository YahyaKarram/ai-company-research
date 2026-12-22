# ai-company-research

Builds a one-page company research brief from a structured company profile:
what the company looks like, which of its observed signals point at manual
work, where automation would pay off first, and what to ask before quoting.

> **Demonstration project.** The sample company is invented. Nothing here comes
> from a client engagement.

## Overview

- Reads a company profile as JSON (industry, size, contact route, observed signals)
- Maps each signal to a concrete automation opportunity
- Suggests an opening that starts from the workflow, not from the tooling
- Lists the discovery questions that have to be answered before a price is quoted
- Writes the result as Markdown, ready to paste into a proposal or a CRM note

The generator is rule based, so every sentence can be traced back to a field in
the input. There is an optional `--use-llm` path that sends the same facts to an
LLM for a prose rewrite; it needs `OPENAI_API_KEY` and is off by default. It is
not used in the example output below.

## Installation

Python 3.9 or newer. No third-party packages.

```bash
git clone https://github.com/YahyaKarram/ai-company-research.git
cd ai-company-research
```

## Usage

```bash
python3 research_brief.py --input data/example_company.json \
    --output examples/example_brief.md
```

With the optional LLM rewrite:

```bash
export OPENAI_API_KEY=...
python3 research_brief.py --input data/example_company.json \
    --output examples/example_brief.md --use-llm
```

## Input format

```json
{
  "name": "Example Precision Works",
  "country": "DE",
  "industry": "precision engineering",
  "employees": 85,
  "website": "https://example-precision.de",
  "contact_route": "contact form, no direct email published",
  "notes": "Job ad for a back-office administrator posted twice this year.",
  "signals": {
    "lead_lists_in_spreadsheet": true,
    "contact_form_only": true,
    "job_post_for_admin": true,
    "no_crm": true
  }
}
```

Known signals: `lead_lists_in_spreadsheet`, `manual_reporting`, `contact_form_only`,
`job_post_for_admin`, `multi_site`, `no_crm`, `excel_exports`. Unknown signals are
listed in the brief instead of being interpreted.

## Example output

```
$ python3 research_brief.py --input data/example_company.json --output examples/example_brief.md
brief written: examples/example_brief.md (252 words)
# Research brief: Example Precision Works
...
```

The full brief is in `examples/example_brief.md`.

## Dependencies

Python standard library only (`json`, `argparse`, `pathlib`). The optional LLM
path uses `urllib.request`.

## License

MIT, see `LICENSE`.
