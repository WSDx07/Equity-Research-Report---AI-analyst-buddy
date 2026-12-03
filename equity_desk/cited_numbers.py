"""Checks for numbers that the Financial Analyst and the advisor's risks state in prose.

A prose line may state a number only when it ends with the filing-line citation that the
Verifier reads: "<text> — <10-K, 10-Q, 8-K or EX-99.1> line <number>: <exact quote>".
The text may state one number, and it must be printed in that filing line (or be the same amount at a
thousands, millions or billions scale). Ratios, margins, returns and P/E stay out of the
prose because the Verifier marks them unsupported; the metrics table prints and checks them.

These checks use the Verifier's own functions, so a line that passes here reaches the
Verifier as a candidate. The Verifier still makes the final mark.
"""
from __future__ import annotations

import re

from equity_desk.desk_verifier import UNCHECKED_RATIO, check_line_source, claim_numbers_text, numbers


# The model sometimes copies the template's brackets: "— <10-K> line 747:".
BRACKETED_DOCUMENT = re.compile(r"—\s*<\s*(10[-\u2010-\u2015][KQ]|8[-\u2010-\u2015]K|EX[-\u2010-\u2015]99\.1)\s*>\s*line\b")


def tidy_citation(text: str) -> str:
    """Remove angle brackets around the document name so the Verifier can read the citation."""
    return BRACKETED_DOCUMENT.sub(r"— \1 line", text)


def cited_number_errors(text: str, filings: dict[str, str]) -> list[str]:
    """Problems with the numbers in one prose line. An empty list means the line can stay."""
    text = tidy_citation(text)
    claim = text.split(" — ", 1)[0]
    values = numbers(claim_numbers_text(claim))
    if not values:
        return []
    if UNCHECKED_RATIO.search(claim):
        return ["states a ratio, margin, return or P/E as a number; name the metrics-table row instead"]
    if len(values) > 1:
        # The Verifier model returns about one mark per line, so a second number is left
        # unmarked and the Verifier removes the whole line. A program name with digits
        # (for example F-35) also counts as a number here.
        return [f"states {len(values)} numbers ({', '.join(values)}); state one number per observation and name programs without digits"]
    problems = []
    for value in values:
        status, reason, _ = check_line_source(value, text, filings)
        if status != "candidate":
            problems.append(f"{value}: {reason}")
    return problems


def keep_cited(lines: list[str], filings: dict[str, str]) -> tuple[list[str], int]:
    """The lines whose numbers pass (with tidied citations), and how many lines were removed."""
    kept = [tidy_citation(line) for line in lines if not cited_number_errors(line, filings)]
    return kept, len(lines) - len(kept)
