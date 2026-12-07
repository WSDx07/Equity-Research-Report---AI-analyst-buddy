"""Build bounded, line-numbered filing excerpts for model context."""
from __future__ import annotations

import re

TERMS = re.compile(r"\b(business|products?|services?|customers?|competition|competitors?|strategy|growth|revenue|earnings|results|outlook|guidance|risks?|uncertaint|cash flow|management.s discussion|item\s+[178])\b", re.I)

ITEM_HEADING = re.compile(r'^\s*item\s+(1a|1b|1c|1|2|7a|7|8|9a|9b|9)\s*[.\-:]\s*(.*)$', re.I)


def annual_sections(text: str, limit: int = 200000) -> dict[str, dict]:
    """Locate substantive 10-K items, preserving the saved text's line numbers.

    Contents entries often repeat headings. Pick the longest bounded occurrence;
    a missing end boundary is not treated as a complete section.
    """
    lines = text.splitlines()
    headings = [(i, m.group(1).upper()) for i, line in enumerate(lines)
                if (m := ITEM_HEADING.match(line))]
    ends = {'1': {'1A', '1B', '1C', '2'}, '1A': {'1B', '1C', '2'},
            '7': {'7A', '8'}, '8': {'9', '9A', '9B'}}
    result = {}
    for key, allowed in ends.items():
        candidates = []
        for pos, (start, item) in enumerate(headings):
            if item != key:
                continue
            end = next((idx for idx, other in headings[pos + 1:] if other in allowed), None)
            if end is not None and end > start:
                candidates.append((end - start, start, end))
        if not candidates:
            result[key] = {'status': 'unavailable', 'reason': 'Item boundaries could not be established.'}
            continue
        _, start, end = max(candidates)
        rows, size = [], 0
        for i in range(start, end):
            row = f'{i + 1}: {lines[i]}'
            if size + len(row) + 1 > limit:
                break
            rows.append(row)
            size += len(row) + 1
        result[key] = {'status': 'complete' if len(rows) == end - start else 'truncated',
                       'start_line': start + 1, 'end_line': end,
                       'shown_end_line': start + len(rows), 'text': '\n'.join(rows)}
    return result


def numbered_excerpt(text: str, limit: int, already_numbered: bool = False) -> str:
    """Keep original line numbers and disclose omissions; never exceed limit."""
    lines = text.splitlines()
    numbered = lines if already_numbered else [f"{i}: {line}" for i, line in enumerate(lines, 1)]
    joined = "\n".join(numbered)
    if len(joined) <= limit:
        return joined
    notice = "[Excerpt selected from filing; omitted lines are not evidence of absence.]\n"
    budget = max(0, limit - len(notice))
    # Favor section headings and relevant lines, with nearby context. Preserve
    # document order so the agent can cite original saved line numbers.
    relevant = {i for i, line in enumerate(numbered) if TERMS.search(line)}
    neighbors = {j for i in relevant for j in (i - 1, i + 1) if 0 <= j < len(numbered)}
    order = list(sorted(relevant)) + list(sorted(neighbors - relevant)) + list(range(len(numbered)))
    chosen, size = set(), 0
    for i in order:
        if i in chosen:
            continue
        line = numbered[i]
        if len(line) + 1 <= budget - size:
            chosen.add(i)
            size += len(line) + 1
    return notice + "\n".join(numbered[i] for i in sorted(chosen))


def cited_excerpts(report: str, filings: dict[str, str], limit_each: int = 20000, *, only_cited: bool = False) -> dict[str, str]:
    """Provide cited lines and adjacent lines first; flag incomplete excerpts."""
    result = {}
    for form, text in filings.items():
        lines = text.splitlines()
        cited = {int(m.group(1)) - 1 for m in re.finditer(re.escape(form) + r"\s*(?:,\s*[^\n]*?,\s*)?line\s+(\d+)", report, re.I)}
        cited = {i for i in cited if 0 <= i < len(lines)}
        radius = 3 if only_cited else 20
        indexes = {j for i in cited for j in range(max(0, i - radius), min(len(lines), i + (4 if only_cited else 6)))}
        if only_cited:
            if not cited:
                continue
            chosen, size = set(), 0
            for i in sorted(cited) + sorted(indexes - cited):
                row = f'{i + 1}: {lines[i]}'
                if size + len(row) + 1 <= limit_each:
                    chosen.add(i)
                    size += len(row) + 1
            notice = '[Cited filing excerpts; other lines omitted.'
            if not cited.issubset(chosen):
                notice += ' Some cited lines exceeded the excerpt limit.'
            result[form] = notice + ']\n' + '\n'.join(f'{i + 1}: {lines[i]}' for i in sorted(chosen))
            continue
        excerpt = "\n".join(f"{i + 1}: {lines[i]}" for i in sorted(indexes))
        if not excerpt:
            excerpt = numbered_excerpt(text, limit_each)
        elif len(excerpt) > limit_each:
            excerpt = numbered_excerpt(excerpt, limit_each, already_numbered=True)
        result[form] = "[Only excerpts are shown; other filing lines were omitted.]\n" + excerpt
    return result


STATEMENT_HEADING = re.compile(r"(?:(?:consolidated|combined|condensed)\s+)*(?:balance\s+sheets?|statements?\s+of\s+(?:income|operations|earnings|cash\s+flows|financial\s+position))", re.I)
STATEMENT_END = re.compile(r"accompanying\s+notes\s+(?:are|to)", re.I)


def statement_excerpt(text: str, limit: int = 40000, span: int = 150) -> str:
    """The primary statements (income, balance sheet, cash flows) with their original line numbers."""
    lines = text.splitlines()
    chosen = []
    for start, line in enumerate(lines):
        if not STATEMENT_HEADING.fullmatch(line.strip()):
            continue
        for index in range(start, min(start + span, len(lines))):
            chosen.append(index)
            if STATEMENT_END.search(lines[index]):
                break
    output, size = [], 0
    for index in sorted(set(chosen)):
        row = f"{index + 1}: {lines[index]}"
        if size + len(row) + 1 > limit:
            output.append("[Statement excerpt cut at its size limit; later lines were omitted.]")
            break
        output.append(row)
        size += len(row) + 1
    return "\n".join(output)
