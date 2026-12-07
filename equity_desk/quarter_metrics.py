"""Extract a narrow, auditable quarterly income-statement layout."""
import json
import re
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP


def quarter_metrics(text, expected_end=None):
    lines = text.splitlines()
    for i, raw in enumerate(lines):
        if not re.fullmatch(r'\s*(?:condensed\s+)?consolidated statements? of (?:income|operations)\s*', raw, re.I):
            continue
        header = lines[i + 1:i + 12]
        if not any(re.search(r'\b(?:in\s+)?millions\b.*\bper share\b', x, re.I) for x in header):
            continue
        if not any(re.search(r'\b13\s+weeks?\s+ended\b', x, re.I) for x in header):
            continue
        dates = re.findall(r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b', ' '.join(header), re.I)
        if len(dates) < 4 or dates[0] != dates[2] or dates[1] != dates[3]:
            continue
        try:
            current, prior = [datetime.strptime(x.replace(',', ''), '%B %d %Y').date() for x in dates[:2]]
        except ValueError:
            continue
        if not 350 <= (current - prior).days <= 380 or (expected_end and current.isoformat() != expected_end):
            continue
        rows = {}
        for index in range(i + 1, min(i + 60, len(lines))):
            parts = lines[index].split('|')
            label = parts[0].strip().casefold()
            if label not in ('total revenue', 'diluted earnings per share'):
                continue
            tokens = [s.strip().replace(',', '') for s in parts[1:]]
            values = [Decimal(s) for s in tokens if re.fullmatch(r'-?\d+(?:\.\d+)?', s)]
            if len(values) == 4:
                rows[label] = (values[:2], index + 1)
        if 'total revenue' not in rows or 'diluted earnings per share' not in rows:
            continue
        rev, rev_line = rows['total revenue']; eps, eps_line = rows['diluted earnings per share']
        if rev[0] < 0 or rev[1] <= 0:
            continue
        growth = ((rev[0] - rev[1]) / abs(rev[1]) * 100).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        return {
            'quarter_revenue': ('Quarter revenue', f'{rev[0]} USD million', f'13 weeks ended {current.isoformat()}; 10-Q line {rev_line}'),
            'quarter_revenue_growth': ('Quarter revenue growth', f'{growth}%', f'({rev[0]} - {rev[1]}) / {rev[1]} × 100; 13 weeks ended {current.isoformat()} vs. {prior.isoformat()}; USD million; 10-Q line {rev_line}'),
            'quarter_diluted_eps': ('Quarter GAAP diluted EPS', f'{eps[0]} USD/share', f'13 weeks ended {current.isoformat()}; 10-Q line {eps_line}'),
        }
    return {}


def render_quarter_metric(key, row):
    return f'| {row[0]} | {row[1]} | {row[2]} | <!-- QUARTER_METRIC {json.dumps({"key": key}, separators=(",", ":"))} -->'


def release_outlook(text):
    """Extract an explicitly worded annual comparable-sales range, if present."""
    pattern = re.compile(r'\bfull[ -]year\s+(20\d{2})\s+outlook\s+for\s+comparable\s+sales\s+growth\s+to\s+(\d+(?:\.\d+)?)%\s*(?:to|[-–—])\s*(\d+(?:\.\d+)?)%', re.I)
    found = []
    for index, line in enumerate(text.splitlines(), 1):
        match = pattern.search(line)
        if match and Decimal(match.group(2)) <= Decimal(match.group(3)):
            found.append((match.group(1), match.group(2), match.group(3), index))
    return found[0] if len(found) == 1 else None


def render_release_outlook(row):
    year, low, high, line = row
    return (f'Insight: Reported comparable-sales growth outlook for fiscal {year}: {low}% to {high}% — '
            f'EX-99.1 line {line}. <!-- RELEASE_OUTLOOK {json.dumps({"key": "comparable_sales"}, separators=(",", ":"))} -->')
