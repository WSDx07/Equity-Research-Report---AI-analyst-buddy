'''Build static, source-preserving investor briefs from saved desk reports.'''

from __future__ import annotations
import ast
import html
import importlib.util
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote, urlsplit
from markdown_it import MarkdownIt
ROOT = Path(__file__).resolve().parent
BRIEF_NAME = 'investor_brief.html'
BRIEF_MARKER = '<!-- INVESTOR_BRIEF_LINK -->'
MARKDOWN = MarkdownIt('commonmark', {'html': False}).enable('table')
ANCHOR_RE = re.compile('<a href="([^"]+)" target="_blank" rel="noopener noreferrer">Open interactive investor brief</a>\\s*' + re.escape(BRIEF_MARKER))

def _decimal(value) -> 'Decimal | None':
    if value is None or isinstance(value, bool):
        return
    try:
        result = Decimal(str(value).replace(',', '').strip())
        if result.is_finite():
            return result
    except (InvalidOperation, ValueError, TypeError):
        return

def _plain(value: 'str | None') -> 'str':
    value = value or ''
    value = re.sub('!\\[([^\\]]*)\\]\\([^)]*\\)', '\\1', value)
    value = re.sub('\\[([^\\]]+)\\]\\((?:<)?([^)>]+)(?:>)?\\)', '\\1', value)
    value = re.sub('<!--.*?-->', '', value)
    value = re.sub('^\\s{0,3}[-*+]\\s+', '', value)
    value = re.sub('^\\s{0,3}>\\s?', '', value)
    value = value.replace(chr(96), '')
    value = re.sub('[*_#]', '', value)
    value = html.unescape(value)
    return re.sub('\\s+', ' ', value).strip()

def _prepare_credit_source_checks(report: 'str') -> 'tuple[str, list[dict]]':
    """Replace long source-check diagnostics with numbered, traceable markers."""
    marker = re.compile(r'\*\*Source check failed; unverified\.\*\*\s*(.*?)(?=\s*\[Source(?:\s|\])|$)', re.I)
    introduction = re.compile(r'^\s*\*\*Some claims in this perspective need source checks\. Treat marked claims as unverified\.\*\*\s*$', re.I)
    checks, cleaned = [], []
    introductory_warning = False
    section = ''
    for line in report.splitlines(keepends=True):
        if re.search(r'\*\*Scenario\.\*\*', line, re.I):
            line = re.sub(r'\s*\*\*Scenario\.\*\*', '', line, flags=re.I)
            line = re.sub(r'^(\s*[-*]\s*)', r'\1**Possible future outcome (not a prediction):** ', line, count=1)
            if not re.match(r'^\s*[-*]\s*\*\*Possible future outcome', line):
                line = '**Possible future outcome (not a prediction):** ' + line
        heading = re.match(r'^#{1,6}\s+(.+?)\s*$', line.rstrip('\r\n'))
        if heading:
            section = heading.group(1)
        if introduction.match(line.rstrip('\r\n')):
            introductory_warning = True
            continue
        match = marker.search(line.rstrip('\r\n'))
        if not match:
            cleaned.append(line)
            continue
        number = len(checks) + 1
        claim = _plain(line[:match.start()])
        reason = match.group(1).strip() or 'The saved source check did not verify this claim.'
        references = line[match.end():].strip()
        checks.append({'number': number, 'section': section, 'claim': claim,
                       'reason': reason, 'references': references})
        # Keep claims that failed verification in the appendix, with the reason.
    if introductory_warning and not checks:
        checks.append({'number': 1, 'section': 'Credit review', 'claim': 'Some claims require source checks.',
                       'reason': 'The saved report does not identify the affected claims in its text; review the original source-check details.', 'references': ''})
    return ''.join(cleaned), checks

def _source_check_appendix(checks: 'list[dict]') -> 'str':
    if not checks:
        return ''
    entries = []
    for item in checks:
        refs = _render_markdown(item['references']) if item['references'] else ''
        entries.append('<li id="source-check-' + str(item['number']) + '"><strong>Unverified '
                       + str(item['number']) + ' · ' + html.escape(item['section']) + ':</strong> '
                       + html.escape(item['claim']) + '<br><span>Source check: '
                       + html.escape(item['reason']) + '</span>' + refs + '</li>')
    return ('<section class="panel data-issues" aria-labelledby="source-check-title">'
            '<h2 id="source-check-title" tabindex="-1">Appendix: Source checks</h2>'
            '<p>Numbered claims in the brief did not pass their source checks. The details below explain why.</p><ol>'
            + ''.join(entries) + '</ol></section>')

def _sections(markdown: 'str') -> 'list[tuple[int, str, str]]':
    sections = []
    level = 0
    heading = ''
    body = []
    for line in markdown.splitlines():
        match = re.match('^(#{1,6})\\s+(.+?)\\s*#*\\s*$', line)
        if match:
            if heading:
                sections.append((level, heading, '\n'.join(body).strip()))
            level, heading, body = len(match.group(1)), match.group(2).strip(), []
        else:
            if not heading:
                continue
            body.append(line)
    if heading:
        sections.append((level, heading, '\n'.join(body).strip()))
    return sections

def _section_text(sections: 'list[tuple[int, str, str]]', pattern: 'str') -> 'str':
    return '\n\n'.join((body for _, heading, body in sections if re.search(pattern, heading, re.I) if body))

def _unique_dirs(directories: 'list[str | Path] | None') -> 'list[Path]':
    result = []
    for directory in directories or []:
        try:
            path = Path(directory).resolve()
        except (OSError, TypeError):
            continue
        if path not in result:
            result.append(path)
    return result

def _load_json(directory: 'Path', filename: 'str') -> 'dict | None':
    path = directory / filename
    if not path.is_file():
        return
    try:
        value = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        pass
    else:
        if isinstance(value, dict):
            return value

def _find_json(directories: 'list[Path]', filename: 'str', predicate=None) -> 'tuple[dict | None, Path | None]':
    for directory in directories:
        value = _load_json(directory, filename)
        if value is None:
            continue
        if predicate is None or predicate(value):
            return value, directory
    return (None, None)

@lru_cache(maxsize=1)
def _worksheet_rules() -> 'dict':
    '''Read the same configured rules that the saved worksheet runner uses.'''

    script = ROOT / '.agents' / 'skills' / 'us-spinoff-worksheet' / 'scripts' / 'worksheet_math.py'
    rules_path = ROOT / 'docs' / 'lab07_worksheet_rules.md'
    spec = importlib.util.spec_from_file_location('_investor_brief_worksheet_math', script)
    if spec is None or spec.loader is None:
        return {}
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.read_rules(rules_path)

def _status(value: 'bool | None') -> 'str':
    if value is True:
        return 'pass'
    return 'fail' if value is False else 'unknown'

def _status_bool(value: 'str | None') -> 'bool | None':
    if not value:
        return
    value = value.casefold()
    if value == 'pass':
        return True
    return False if value == 'fail' else None

def price_scenario(price, low_case_value, liquidity_supported: 'bool | None', no_material_unknowns: 'bool | None', safety_price_multiple=Decimal('0.85')) -> 'dict':
    '''Apply the Lab 07 worksheet view and conviction rules to a price.'''

    price_value, low_value = _decimal(price), _decimal(low_case_value)
    multiple = _decimal(safety_price_multiple)
    margin, view, price_pass = None, 'not computed', None
    if price_value is not None and price_value > 0 and low_value is not None:
        margin = (low_value - price_value) / price_value * Decimal('100')
        view = 'more than price' if margin > 0 else 'less than price'
        if multiple is not None:
            price_pass = price_value <= multiple * low_value
    states = [price_pass, liquidity_supported, no_material_unknowns]
    conviction = 'low' if False in states else 'high' if all((state is True for state in states)) else 'not computed'
    return {'margin_of_safety_percent': str(margin) if margin is not None else None, 'view': view, 'conviction': conviction, 'conditions': {'price_at_or_below_low_case_threshold': _status(price_pass), 'purchase_size_within_liquidity_limit': _status(liquidity_supported), 'no_material_unknowns': _status(no_material_unknowns)}}

def credit_bottom_line(calculations: 'dict | None', flags: 'dict | None') -> 'str':
    """One plain sentence a reader sees first. Built by code from saved calculations and flags; not a rating."""
    annual = (calculations or {}).get('10-K') or {}
    strengths, watch, unknown = [], [], []
    coverage = _decimal(annual.get('interest_coverage_x'))
    if coverage is not None and coverage > 1:
        strengths.append(f'operating income covered interest expense {coverage:.1f} times in the latest annual filing')
    surplus = _decimal(annual.get('operating_cash_flow_less_capex_usd'))
    if surplus is not None and surplus > 0:
        strengths.append(f'operating cash flow exceeded capital spending by ${surplus / 1000000:,.0f} million in the latest annual filing')
    elif surplus is not None and surplus < 0:
        watch.append(f'capital spending exceeded operating cash flow by ${-surplus / 1000000:,.0f} million')
    for flag in (flags or {}).get('flags', []):
        label = re.sub(r'\s*\((?:latest 10-Q, )?defined coverage\)|\s*\(latest 10-Q\)', '', str(flag.get('label', ''))).strip()
        if not label:
            continue
        if flag.get('status') == 'triggered':
            watch.append(label[0].lower() + label[1:])
        elif flag.get('status') == 'insufficient_evidence':
            unknown.append(label[0].lower() + label[1:])
    if not (strengths or watch or unknown):
        return ''
    parts = []
    if strengths:
        parts.append('Strengths: ' + '; '.join(strengths) + '.')
    if watch:
        parts.append('Watch: ' + '; '.join(dict.fromkeys(watch)) + '.')
    if unknown:
        parts.append('Our automatic review could not establish: ' + '; '.join(dict.fromkeys(unknown)) + '.')
    return 'Credit bottom line (not a rating): ' + ' '.join(parts)


def credit_scenario(cash, defined_debt, cash_decline_percent, debt_increase_percent) -> 'dict':
    '''Calculate stress balances; no credit rating or distress threshold is applied.'''

    cash_value, debt_value = _decimal(cash), _decimal(defined_debt)
    cash_change, debt_change = _decimal(cash_decline_percent), _decimal(debt_increase_percent)
    stressed_cash = cash_value * (Decimal('1') - cash_change / Decimal('100')) if cash_value is not None and cash_change is not None else None
    stressed_debt = debt_value * (Decimal('1') + debt_change / Decimal('100')) if debt_value is not None and debt_change is not None else None
    net_debt = stressed_debt - stressed_cash if stressed_debt is not None and stressed_cash is not None else None
    if net_debt is not None:
        return {'stressed_cash_usd': str(stressed_cash) if stressed_cash is not None else None, 'stressed_defined_debt_usd': str(stressed_debt) if stressed_debt is not None else None, 'stressed_net_debt_usd': str(net_debt)}
    return {'stressed_cash_usd': None, 'stressed_defined_debt_usd': None, 'stressed_net_debt_usd': None}

def _worksheet_path(directories: 'list[Path]') -> 'Path | None':
    candidates = [path for directory in directories for path in directory.glob('worksheet-*.md') if path.is_file()]
    if candidates:
        return max(candidates, key=(lambda path: path.stat().st_mtime))

def _worksheet_text(report: 'str', directories: 'list[Path]') -> 'str':
    path = _worksheet_path(directories)
    if path:
        try:
            return path.read_text(encoding='utf-8')
        except OSError:
            pass

def _number_after(pattern: 'str', text: 'str') -> 'Decimal | None':
    match = re.search(pattern, text, re.I | re.M)
    if match:
        return _decimal(match.group(1))

def _price_inputs(worksheet: 'str', rules: 'dict') -> 'dict | None':
    if not worksheet:
        return
    target = re.split('(?im)^## Live release view\\s*$', worksheet, maxsplit=1)[0]
    price = _number_after('(?:Dated|Market) market price:\\s*\\$?([\\d,]+(?:\\.\\d+)?)\\s+USD per share', target)
    low_case = _number_after('Low[- ]case value per share:\\s*([\\d,]+(?:\\.\\d+)?)\\s+USD per share', target)
    date_match = re.search('(?:Dated|Market) market price:.*?\\bon\\s+(\\d{4}-\\d{2}-\\d{2})', target, re.I)
    if price is None or price <= 0 or low_case is None or not date_match:
        return
    median = _number_after('Median daily dollar volume:\\s*([\\d,]+(?:\\.\\d+)?)\\s+USD', target)
    purchase = _number_after('Client purchase:\\s*([\\d,]+(?:\\.\\d+)?)\\s+USD', target)
    liquidity_supported = None
    liquidity_match = re.search('Liquidity support:\\s*(supported|unsupported|not known|unavailable)', target, re.I)
    if liquidity_match:
        liquidity_supported = liquidity_match.group(1).casefold() == 'supported'
    live_text = _section_text(_sections(worksheet), 'Live release view')
    liquidity_rule = re.search('purchase size within liquidity limit:\\s*(pass|fail|unknown)', live_text, re.I)
    no_unknowns_rule = re.search('no material[^:]*:\\s*(pass|fail|unknown)', live_text, re.I)
    if liquidity_supported is None and liquidity_rule:
        liquidity_supported = _status_bool(liquidity_rule.group(1))
    debt_section = _section_text(_sections(target), 'Debt and parent')
    items = re.findall('(?im)^\\s*-\\s*(?:Debt raised|Cash use|Parent liabilities|Parent restrictions|Debt covenants):\\s*(.+)$', debt_section)
    if items:
        no_material_unknowns = not any((re.search('not known|unknown|unavailable', item, re.I) for item in items))
    else:
        no_material_unknowns = _status_bool(no_unknowns_rule.group(1)) if no_unknowns_rule else None
    multiple = _decimal(rules.get('safety_price_multiple')) or Decimal('0.85')
    participation = _decimal(rules.get('max_volume_participation'))
    proxy = bool(re.search(r'weighted.average diluted EPS shares|fallback proxy', target, re.I))
    conflict = bool(re.search(r'(?:do not provide|no|not)\s+(?:a\s+)?computed low[\u2011\u2013-]case', _section_text(_sections(target), 'Judgment'), re.I))
    return {'baseline_price_usd': str(price), 'price_date': date_match.group(1) if date_match else None, 'low_case_value_per_share_usd': str(low_case), 'share_proxy': proxy, 'judgment_conflict': conflict, 'safety_price_multiple': str(multiple), 'max_volume_participation': str(participation) if participation is not None else None, 'median_daily_dollar_volume_usd': str(median) if median is not None else None, 'client_purchase_size_usd': str(purchase) if purchase is not None else None, 'liquidity_supported': liquidity_supported, 'no_material_unknowns': no_material_unknowns, 'baseline_calculation': price_scenario(price, low_case, liquidity_supported, no_material_unknowns, multiple)}

def _accession_url(cik, accession) -> 'str | None':
    if cik is None or accession is None:
        return
    cik_text = re.sub('\\D', '', str(cik)).lstrip('0')
    accession_text = re.sub('\\D', '', str(accession))
    if not cik_text or len(accession_text) < 10:
        return
    return f'https://www.sec.gov/Archives/edgar/data/{cik_text}/{accession_text}/{accession_text}-index.htm'

def _chart_series(label: 'str', unit: 'str', observations: 'list[dict]') -> 'dict | None':
    valid = []
    for row in observations:
        value = _decimal(row.get('value'))
        date = str(row.get('date') or '')
        if value is None or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', date) or not row.get('filed') or not row.get('source_url'):
            continue
        valid.append({**row, 'date': date, 'value': str(value)})
    if len(valid) < 2:
        return
    valid = sorted(valid, key=(lambda row: row['date']))[-2:]
    if valid[0]['date'] == valid[1]['date'] or valid[0].get('unit') != valid[1].get('unit'):
        return
    return {'label': label, 'unit': unit, 'observations': valid}

def _equity_charts(facts: 'dict | None') -> 'list[dict]':
    if not facts:
        return []
    cik = (facts.get('company') or {}).get('cik')
    labels = {'total_revenue': 'Revenue', 'operating_income': 'Operating income', 'net_income': 'Net income', 'cash_and_cash_equivalents': 'Cash and cash equivalents', 'long_term_debt_noncurrent': 'Long-term debt, noncurrent', 'diluted_eps': 'Diluted earnings per share'}
    charts = []
    for key, label in labels.items():
        concept = (facts.get('concepts') or {}).get(key) or {}
        current, prior = concept.get('current') or {}, concept.get('prior') or {}
        if not prior or current.get('end') == prior.get('end'):
            continue
        if bool(current.get('start')) != bool(prior.get('start')):
            continue
        if current.get('start'):
            try:
                from datetime import date as _date
                durations = [(_date.fromisoformat(row['end']) - _date.fromisoformat(row['start'])).days for row in (prior, current)]
                if min(durations) < 0 or abs(durations[0] - durations[1]) > 14:
                    continue
            except (KeyError, TypeError, ValueError):
                continue
        unit = str(concept.get('unit') or current.get('unit') or 'reported units')
        observations = []
        for name, row in ('Prior', prior), ('Current', current):
            period = f'{row.get('start')} to {row.get('end')}' if row.get('start') else f'As of {row.get('end')}'
            observations.append({'date': str(row.get('end') or ''), 'period': period, 'value': row.get('val'), 'unit': unit, 'filed': row.get('filed'), 'form': row.get('form') or name, 'source_url': _accession_url(cik, row.get('accn'))})
        series = _chart_series(label, unit, observations)
        if series:
            charts.append(series)
        if not len(charts) >= 4:
            continue
        break
    return charts

def _credit_bundle(directories: 'list[Path]') -> 'tuple[dict | None, dict | None, dict | None]':
    for directory in directories:
        facts = _load_json(directory, 'facts.json')
        if not facts or 'metrics_by_filing' not in facts:
            continue
        calculations = _load_json(directory, 'calculations.json') or {}
        flags = _load_json(directory, 'financial_flags.json') or {}
        return facts, calculations, flags
    return (None, None, None)

def _credit_charts(facts: 'dict | None', calculations: 'dict | None') -> 'list[dict]':
    if not facts:
        return []
    cik = (facts.get('company') or {}).get('cik')
    by_filing = facts.get('metrics_by_filing') or {}
    calculated = calculations or {}
    filings = []
    for form, metrics in by_filing.items():
        ends = [row.get('end') for row in metrics.values() if isinstance(row, dict) if row.get('end')]
        if ends:
            filings.append((max(ends), form, metrics))
    filings.sort(key=(lambda row: row[0]))
    if len(filings) < 2:
        return []
    cash_rows = []
    debt_rows = []
    for end, form, metrics in filings:
        cash = metrics.get('cash') or {}
        if cash.get('unit') == 'USD':
            cash_rows.append({'date': end, 'period': f'{form}, as of {end}', 'value': cash.get('value'), 'unit': 'USD', 'filed': cash.get('filed'), 'form': form, 'source_url': _accession_url(cik, cash.get('accession'))})
        debt = (calculated.get(form) or {}).get('defined_debt_usd')
        source = metrics.get('debt_current') or metrics.get('debt_noncurrent') or {}
        if debt is None:
            continue
        debt_rows.append({'date': end, 'period': f'{form}, as of {end}', 'value': debt, 'unit': 'USD', 'filed': source.get('filed'), 'form': form, 'source_url': _accession_url(cik, source.get('accession'))})
        continue
    charts = []
    cash = _chart_series('Cash and cash equivalents', 'USD', cash_rows)
    debt = _chart_series('Defined long-term debt', 'USD', debt_rows)
    if cash:
        charts.append(cash)
    if debt:
        charts.append(debt)
    return charts

def _credit_scenario(facts: 'dict | None', calculations: 'dict | None', flags: 'dict | None') -> 'dict | None':
    if not facts:
        return
    by_filing = facts.get('metrics_by_filing') or {}
    filings = []
    for form, metrics in by_filing.items():
        ends = [row.get('end') for row in metrics.values() if isinstance(row, dict) if row.get('end')]
        if ends:
            filings.append((max(ends), form, metrics))
    filings.sort(key=(lambda row: row[0]))
    if not filings:
        return
    latest_end, latest_form, latest_metrics = filings[-1]
    prior_end, prior_form, prior_metrics = filings[-2] if len(filings) > 1 else (None, None, {})
    latest_cash, prior_cash = latest_metrics.get('cash') or {}, prior_metrics.get('cash') or {}
    calculation_rows = calculations or {}
    debt = (calculation_rows.get(latest_form) or {}).get('defined_debt_usd')
    prior_debt = (calculation_rows.get(prior_form) or {}).get('defined_debt_usd') if prior_form else None
    cash_value, debt_value = _decimal(latest_cash.get('value')), _decimal(debt)
    if cash_value is None and debt_value is None:
        return
    company = facts.get('company') or {}
    latest_debt_source = latest_metrics.get('debt_current') or latest_metrics.get('debt_noncurrent') or {}
    prior_debt_source = prior_metrics.get('debt_current') or prior_metrics.get('debt_noncurrent') or {}
    flag_rows = [row for row in (flags or {}).get('flags', []) if isinstance(row, dict)]
    prior_cash_value, prior_debt_value = _decimal(prior_cash.get('value')), _decimal(prior_debt)
    latest_accession = latest_cash.get('accession') or latest_debt_source.get('accession')
    prior_accession = prior_cash.get('accession') or prior_debt_source.get('accession')
    def has_period_flag(prefix: 'str', allowed_concepts: 'set[str]', current_total: 'Decimal | None', prior_total: 'Decimal | None') -> 'bool':
        if not prior_end or current_total is None or prior_total is None:
            return False
        for flag in flag_rows:
            if not str(flag.get('key') or '').startswith(prefix):
                continue
            inputs = [row for row in flag.get('inputs', []) if isinstance(row, dict)]
            current_inputs = [row for row in inputs if row.get('slot') == 'current']
            prior_inputs = [row for row in inputs if row.get('slot') == 'prior']
            if not current_inputs or not prior_inputs:
                continue
            if any((row.get('end') != latest_end or row.get('unit') != 'USD' for row in current_inputs)):
                continue
            if any((row.get('end') != prior_end or row.get('unit') != 'USD' for row in prior_inputs)):
                continue
            if not set((row.get('concept') for row in inputs)).issubset(allowed_concepts):
                continue
            current_sum = sum((_decimal(row.get('value')) or Decimal('0') for row in current_inputs), Decimal('0'))
            prior_sum = sum((_decimal(row.get('value')) or Decimal('0') for row in prior_inputs), Decimal('0'))
            if current_sum != current_total:
                continue
            if prior_sum != prior_total:
                continue
            return True
        return False

    cash_flag = has_period_flag('declining_cash', {'cash_and_cash_equivalents'}, cash_value, prior_cash_value)
    debt_flag = has_period_flag('rising_debt', {'long_term_debt_current', 'long_term_debt_noncurrent'}, debt_value, prior_debt_value)
    return {'latest_form': latest_form, 'latest_period_end': latest_end, 'latest_filed': latest_cash.get('filed') or latest_debt_source.get('filed'), 'latest_source_url': _accession_url(company.get('cik'), latest_accession), 'cash_usd': str(cash_value) if cash_value is not None else None, 'prior_cash_usd': str(prior_cash_value) if prior_cash_value is not None else None, 'prior_period_end': prior_end, 'prior_source_url': _accession_url(company.get('cik'), prior_accession), 'defined_debt_usd': str(debt_value) if debt_value is not None else None, 'prior_defined_debt_usd': str(prior_debt_value) if prior_debt_value is not None else None, 'cash_flag_available': cash_flag, 'debt_flag_available': debt_flag}

def _company(report: 'str', facts: 'dict | None', credit_facts: 'dict | None') -> 'tuple[str, str]':
    for data in facts, credit_facts:
        company = (data or {}).get('company') or {}
        if not (company.get('name') or company.get('ticker')):
            pass
        else:
            return str(company.get('name') or company.get('ticker') or 'Company unavailable'), str(company.get('ticker') or 'Unavailable')
            match = re.search('(?im)^#\\s+(?:Credit Challenge Desk:\\s*)?(.+?)\\s+\\(([A-Z0-9][A-Z0-9.\\-]{0,14})\\)\\s*$', report)
            if not match:
                break
            return match.group(1), match.group(2)
    return ('Company unavailable', 'Unavailable')

def _analysis_date(report: 'str', facts: 'dict | None', credit_facts: 'dict | None') -> 'str':
    match = re.search('(?im)^\\*\\*Analysis date:\\*\\*\\s*(\\d{4}-\\d{2}-\\d{2})\\s*$|^Analysis date:\\s*(\\d{4}-\\d{2}-\\d{2})\\s*$', report)
    if match:
        return match.group(1) or match.group(2)
    return str((facts or {}).get('as_of') or (credit_facts or {}).get('as_of') or 'Unavailable')

def recommendation_section(report: str) -> slice | None:
    """Find the complete advisor section, including subheadings and tables."""
    headings = list(re.finditer(r'(?m)^(#{1,6})[ \t]+(.+?)[ \t]*$', report))
    candidates = [i for i, heading in enumerate(headings)
                  if heading[2].casefold() == 'investment recommendation']
    if len(candidates) != 1:
        return None
    index = candidates[0]
    level = len(headings[index][1])
    end = next((heading.start() for heading in headings[index + 1:] if len(heading[1]) <= level), len(report))
    return slice(headings[index].start(), end)


def _recommendation(report: 'str') -> 'tuple[str, str]':
    section = recommendation_section(report)
    body = _sections(report[section])[0][2] if section else ''
    matches = re.findall(r'(?im)^[ \t]*\*\*(Buy|Hold|Sell)\*\*[ \t]*(?:[—–-][ \t]*)?(.*)$', body)
    if len(matches) == 1:
        return matches[0][0].title(), _plain(matches[0][1])
    return ('Unavailable in this report', '')

def at_a_glance(report: 'str') -> 'list[tuple[str, str]]':
    """The rating, the reason in one sentence, the deciding metric and what would change it, from the saved report."""
    recommendation, thesis = _recommendation(report)
    if recommendation == 'Unavailable in this report':
        return []
    section = report[recommendation_section(report)]
    sections = _sections(section)
    rows = [('Rating', recommendation)]
    why = _section_text(sections, rf'^Why {recommendation}\b|^Investment (?:thesis|rationale)$')
    reason = next((line.strip() for line in why.splitlines()
                   if line.strip() and not line.lstrip().startswith(('|', 'Deciding metric', '-', '*', '<'))), '')
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', thesis) if thesis else []
    if reason:
        rows.append(('Why', re.split(r'(?<=[.!?])\s+(?=[A-Z])', _plain(reason))[0]))
    elif sentences:
        rows.append(('Why', sentences[0]))
        support = next((sentence for sentence in sentences[1:]
                        if re.match(r'Management (?:highlights|expects|identifies|points to)\b', sentence)), '')
        if support:
            rows.append(('Another factor', support))
    metric = re.search(r'Deciding metric selected by the advisor:\s*\n(?:\s*\n)?\|[^\n]*\n\|[^\n]*\n\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|', section)
    if metric:
        rows.append(('Deciding metric', f'{metric.group(1)}: {metric.group(2)}'))
    risk = re.search(r'(?im)^[-*] +Risk:\s*(.+)$', section)
    if risk:
        rows.append(('Main risk', _plain(risk[1])))
    triggers = [_plain(line) for line in _section_text(sections, r'^What (?:would|could) change').splitlines()
                if line.strip().startswith(('- ', '* '))]
    picked = [next((x for x in triggers if x.startswith(word)), '') for word in ('Upgrade', 'Downgrade')]
    if any(picked):
        rows.append(('What would change it', ' '.join(x if x.endswith(('.', '!', '?')) else x + '.'
                                                      for x in picked if x)))
    elif triggers:
        rows.append(('What would change it', triggers[0]))
    elif sentences:
        pending = re.search(r'\bpending (.+)$', sentences[-1], re.I)
        if pending:
            rows.append(('What would change it', 'The advisor is waiting for ' + pending[1]))
    return rows


OPENING_LINK = 'Explore the full analysis'
OPENING_BLOCK = re.compile(
    rf'(?ms)^## (?:Investment decision|Credit assessment) at a glance\n\n(?:(?!^#).)*?'
    rf'^(?:\[{re.escape(OPENING_LINK)}(?: ↓)?\]\(#[\w-]+\)|'
    r"The recommendation and reasons are the advisor's judgment\. See the verified report and evidence below\.|"
    r"A clear Buy, Hold, or Sell recommendation is unavailable in the saved report\.(?=\n\n(?:#|\Z)))[ \t]*\n*"
)


# Report headings (level 1 or 2) that the "more below" row links to, with a short client label.
MORE_BELOW_HEADINGS = (
    (r'Investment Recommendation', 'Full recommendation'),
    (r'Credit interpretation', 'Credit interpretation'),
    (r'Overview', 'Company overview'),
    (r'What the filings show', 'What the filings show'),
    (r'Verification table', 'Numbers checked against the filings'),
    (r'Financial flags', 'Financial red flags'),
    (r'Five-year history', 'Five-year history'),
    (r'Macro conditions\b.*', 'Macro and news'),
    (r'Credit Challenge Desk', 'Credit desk'),
    (r'Three perspectives on credit risk', 'Three credit perspectives'),
    (r'Worksheet view', 'Valuation worksheet'),
    (r'Evidence gaps|Evidence and limits', 'Evidence gaps and limits'),
)

# Brief sections (element ids) that the "more below" row links to, in page order.
MORE_BELOW_BRIEF = (
    ('analyst', 'Our AI analysts’ views'),
    ('overview', 'Report context'),
    ('outlook', 'Outlook and company developments'),
    ('price-title', 'Share price scenario'),
    ('credit-title', 'Credit stress scenarios'),
    ('charts-title', 'Financial charts'),
    ('five-year-title', 'Five-year history'),
    ('key-evidence', 'Key evidence'),
    ('report-risks', 'Risks and evidence gaps'),
    ('worksheet-calculations', 'Worksheet calculations'),
    ('credit-calculations', 'Credit calculations and flags'),
    ('report-sources', 'Source links'),
)

MORE_BELOW_CSS = (
    '.more-below{margin:1.1rem 0 0;padding:.85rem 0 0;border-top:1px solid #dce4e5}'
    '.more-below .more-below-title{margin:0 0 .5rem;font-size:.95rem}'
    '.more-below ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:.45rem}'
    '.more-below li{margin:0}'
    '.more-below li a[href]{display:inline-block;padding:.3rem .7rem;border:1px solid #9cc3bb;border-radius:999px;'
    'background:#f3f8f6;color:#174f47;font-size:.88rem;font-weight:600;text-decoration:none;line-height:1.4}'
    '.more-below li a[href]:hover{background:#e3f0ec;color:#174f47}'
    '.more-below li a[href]:focus-visible{outline:3px solid #f59e0b;outline-offset:2px}'
    '.five-year .table-scroll{overflow-x:auto}.five-year table{border-collapse:collapse;width:100%;min-width:720px;font-size:.9rem}'
    '.five-year th,.five-year td{border-bottom:1px solid #dce4e5;padding:.45rem .55rem;text-align:right;white-space:nowrap}'
    '.five-year th{white-space:normal;vertical-align:bottom}'
    '.five-year th:first-child,.five-year td:first-child{text-align:left;white-space:normal;min-width:15rem}'
)


def heading_below_label(heading: str) -> str:
    """The client label for a report heading, or '' when the row does not list it."""
    return next((label for pattern, label in MORE_BELOW_HEADINGS
                 if re.fullmatch(pattern, heading.strip(), re.I)), '')


def more_below_html(links: list[tuple[str, str]]) -> str:
    """A row under the summary that shows what is further down the page, with a link to each part."""
    if not links:
        return ''
    count = len(links)
    items = ''.join(f'<li><a href="#{html.escape(target)}">{html.escape(label)}</a></li>' for target, label in links)
    return ('<nav class="more-below" aria-label="More in this report"><p class="more-below-title">'
            f'<strong>{count} more {"part" if count == 1 else "parts"} below this summary</strong> '
            '<span aria-hidden="true">↓</span> Pick one, or scroll down.</p><ul>' + items + '</ul></nav>')


def credit_assessment_text(report: str, calculations: dict | None, flags: dict | None) -> str:
    saved = _section_text(_sections(report), r'^Credit assessment(?: at a glance)?$')
    return (_plain(saved.split('\n', 1)[0]) or
            credit_bottom_line(calculations, flags).removeprefix('Credit bottom line (not a rating): '))


def report_opening(report: str, kind: str, *, credit_assessment: str = '', target: str = '') -> str:
    """Build the same client summary for Markdown, the brief, and the desk UI."""
    headings = {heading.casefold() for _, heading, _ in _sections(report)}
    if kind == 'credit':
        title = 'Credit assessment'
        assessment = credit_assessment or credit_assessment_text(report, None, None)
        if not assessment:
            assessment = 'The saved evidence does not support a concise credit assessment.'
        body = assessment + '\n\nThis is the desk’s assessment. Dated agency ratings and source-check limits are in the detailed report.'
        target = target or ('credit-interpretation' if 'credit interpretation' in headings else
                            'what-the-filings-show' if 'what the filings show' in headings else '')
    else:
        title = 'Investment decision'
        rows = dict(at_a_glance(report))
        if rows:
            body = f"**Analyst recommendation:** {rows['Rating']}\n\n"
            body += '\n\n'.join(f'**{label}:** {_client_language(rows[label])}' for label in
                                ('Why', 'Another factor', 'Main risk', 'What would change it') if rows.get(label))
            if 'Why' not in rows:
                body += '\n\nThe saved report does not give a clear reason for this recommendation.'
            body += '\n\nThis is the advisor’s judgment. The detailed report shows the financial evidence and its limits.'
        else:
            body = 'A clear Buy, Hold, or Sell recommendation is unavailable in the saved report.'
        target = target or next((heading for heading in ('investment-recommendation', 'verified-agent-team-report',
                                                        'evidence-gaps', 'one-desk-report')
                                 if heading.replace('-', ' ') in headings), '')
    link = f'\n\n[{OPENING_LINK}](#{target})' if target else ''
    return f'## {title} at a glance\n\n{body}{link}\n\n'


def _client_language(text: str) -> str:
    return (text.replace('top‑line growth', 'revenue growth')
            .replace('top-line growth', 'revenue growth')
            .replace('growth catalysts', 'sources of growth')
            .replace('margin sustainability', 'whether margins can hold up'))


def with_equity_opening(report: str) -> str:
    """Insert the overview outside the checked contents of a One Desk report."""
    report = strip_leading_brief_link(report)
    first_line, _, body = report.partition('\n\n')
    body = OPENING_BLOCK.sub('', body, count=1)
    return first_line + '\n\n' + report_opening(body, 'one-desk') + body


def equity_reading_order(report: str, evidence_heading: str = '') -> str:
    """Move the full section in a reading copy without editing evidence text."""
    section = recommendation_section(report)
    if not section:
        return report
    return report[section].rstrip() + '\n\n' + evidence_heading + report[:section.start] + report[section.stop:]


def generate_equity_report(verified_path: Path, data_dirs: list[Path]) -> Path:
    """Export a reading copy of the verified report for the standalone desk."""
    report = strip_leading_brief_link(verified_path.read_text(encoding='utf-8'))
    output = verified_path.with_name('equity_report.md')
    output.write_text(report_opening(report, 'equity') + equity_reading_order(report, '## Supporting research\n\n'),
                      encoding='utf-8', newline='\n')
    generate_investor_brief(output, kind='equity', data_dirs=data_dirs)
    return output


def _question(report: 'str', worksheet: 'str', kind: 'str', recommendation: 'str') -> 'str':
    if kind in {'equity', 'one-desk'} and (_price_inputs(worksheet, _worksheet_rules()) or {}).get('judgment_conflict'):
        return 'What evidence would clarify the valuation and the risks in the saved worksheet?'
    match = re.search('(?im)^\\s*>?\\s*\\*\\*The question:\\*\\*\\s*(.+)$', report)
    if match and kind == 'credit':
        return _plain(match.group(1))
    match = re.search('(?im)^\\s*Evidence in the next filing that would change the view:\\s*(.+)$', worksheet)
    if match:
        return 'What evidence in the next filing could change the saved worksheet view? ' + _plain(match.group(1))
    if recommendation != 'Unavailable in this report':
        return f"What evidence would change the report's saved {recommendation} recommendation?"
    if kind == 'credit':
        return "What do the available filings show about the issuer's reported financial cushion and potential pressure?"
    return 'What evidence would change the conclusion in the saved report?'

def _resolution(report: 'str', kind: 'str', recommendation: 'str', thesis: 'str') -> 'str':
    if recommendation != 'Unavailable in this report':
        return f'Saved analyst recommendation: {recommendation}. {thesis}'.strip()
    judge = _section_text(_sections(report), "Credit Review Judge|Judge's assessment|Judge")
    paragraphs = [line.strip() for line in judge.splitlines() if line.strip() if not line.startswith('#')]
    if paragraphs:
        return _plain(paragraphs[0])
    if re.search('The desk does not assign a credit rating or predict default', report, re.I):
        return 'The desk does not assign a credit rating or predict default.'
    return ''

def _risks(report: 'str') -> 'list[str]':
    result = []
    for _, heading, body in _sections(report):
        risk_heading = bool(re.search('risk|pressure|evidence gaps|financial flags|credit interpretation', heading, re.I))
        if risk_heading or re.search('(?im)^\\s*[-*]\\s*Risk:', body):
            for line in body.splitlines():
                if line.strip().startswith(('- ', '* ')):
                    value = _plain(line)
                    if not value:
                        continue
                    if re.search('unsupported (numeric )?claim removed|no flag applies only', value, re.I):
                        continue
                    result.append(value)
    return list(dict.fromkeys(result))[:5]

def _evidence(report: 'str') -> 'list[tuple[str, str]]':
    result = []
    for _, heading, body in _sections(report):
        if re.search('verification table|audit appendix|source log|^appendix$', heading, re.I):
            continue
        for line in body.splitlines():
            row = line.strip()
            if not row.startswith(('- ', '* ')):
                continue
            if not re.search('(?:10-K|10-Q|8-K|EX-99\\.1|SEC|FRED|accession|\\]\\(https?://|https?://)', row, re.I):
                continue
            if re.search('unsupported (numeric )?claim removed|no verifiable filing-line source', row, re.I):
                continue
            result.append((heading, row[2:].strip()))
    return result[:6]

def _analyst_views(report: 'str', kind: 'str', issues: 'list[str]') -> 'str':
    sections = _sections(report)
    cards = []
    if kind in {'equity', 'one-desk'}:
        section = recommendation_section(report)
        if section:
            content = report[section]
            content = re.sub(r'^#{1,6}[ \t]+', '### ', content, count=1)
            content = re.sub(r'(?m)^#{3,6} (?!(?:Investment Recommendation)[ \t]*$)', '#### ', content)
            cards.append('<article class="recommendation-detail" id="investment-recommendation" tabindex="-1" aria-label="Investment recommendation">'
                         '<p class="muted">This is the advisor’s judgment. Its thesis is not independently checked by the verifier.</p>'
                         + _render_markdown(content) + '</article>')
        else:
            _add_data_issue(issues, 'Equity analyst view', 'the saved report did not contain an extractable advisor thesis.')
    if kind in {'credit', 'one-desk'}:
        judge_index = next((i for i, (_, heading, _) in enumerate(sections) if re.search(r'^Credit Review Judge\s*$', heading, re.I)), None)
        if judge_index is not None:
            level, _, introduction = sections[judge_index]
            parts = []
            if re.search(r'source checks|unverified|failed', introduction, re.I):
                parts.append('<p><strong>Source-check warning:</strong> Some claims in this assessment need review. Claims marked as unverified have not passed their source checks.</p>')
            for child_level, heading, body in sections[judge_index + 1:]:
                if child_level <= level:
                    break
                if re.search(r'^(In plain English|What supports this view|What this view questions|What could change|What we still need to know)$', heading, re.I) and body.strip():
                    explanation = '<p class="muted">These are possible future outcomes the analyst considered. They are not predictions or confirmed events.</p>' if heading == 'What could change' else ''
                    parts.append('<h4>' + html.escape(heading) + '</h4>' + explanation + _render_markdown(body))
            if not parts and introduction.strip():
                parts.append(_render_markdown(introduction))
            if parts:
                cards.append('<article><h3 id="credit-assessment" tabindex="-1">Credit analyst’s view</h3><p class="muted">This is the simulated Credit Review Judge’s assessment, including its uncertainties and source-check results.</p>' + ''.join(parts) + '</article>')
        if not any('Credit analyst’s view' in card for card in cards):
            _add_data_issue(issues, 'Credit analyst view', 'the saved report did not contain an extractable Credit Review Judge assessment.')
    return '<section class="panel analyst-view" id="analyst" tabindex="-1" aria-labelledby="analyst-title"><div class="section-kicker">DESK RESEARCH</div><h2 id="analyst-title">Our AI analysts’ views</h2>' + ''.join(cards) + '</section>' if cards else ''

def _financial_analyst_analysis(report: 'str', kind: 'str', issues: 'list[str]', *, include_equity: bool = True) -> 'str':
    """Present saved financial interpretations without creating new claims."""
    sections = _sections(report)
    cards = []
    if include_equity and kind in {'equity', 'one-desk'}:
        index = next((i for i, (_, heading, _) in enumerate(sections)
                      if re.fullmatch(r'Investment Recommendation', heading, re.I)), None)
        if index is not None:
            level, _, body = sections[index]
            thesis = next((line.strip() for line in body.splitlines()
                           if re.match(r'^\s*\*\*(?:Buy|Hold|Sell)\*\*', line, re.I)), '')
            paragraphs, table = [], ''
            for child_level, heading, child_body in sections[index + 1:]:
                if child_level <= level:
                    break
                if not re.search(r'^(?:Why\b|Investment (?:thesis|rationale)|Reasons? for)', heading, re.I):
                    continue
                narrative = child_body.split('Deciding metric selected by the advisor:', 1)[0]
                narrative = re.sub(r'(?s)<!--.*?-->', '', narrative)
                narrative = '\n'.join(line for line in narrative.splitlines()
                                      if not line.lstrip().startswith('|')
                                      and not re.search(r'unsupported (?:numeric )?claim removed', line, re.I)).strip()
                if narrative:
                    paragraphs.append(_render_markdown(narrative))
                metric_lines = [re.sub(r'\s*<!--.*?-->\s*$', '', line)
                                for line in child_body.splitlines() if line.lstrip().startswith('|')]
                if len(metric_lines) >= 3:
                    table = '<h4>Metric selected by the advisor</h4><div class="financial-table">' + _render_markdown('\n'.join(metric_lines)) + '</div>'
                break
            if not paragraphs and thesis:
                paragraphs.append(_render_markdown(thesis))
            if paragraphs:
                cards.append('<article><h3>Equity: what the financial evidence means</h3>'
                             '<p class="muted">The advisor’s interpretation is a judgment and is not independently checked by the verifier. '
                             'Reported metrics and calculations retain the periods and sources given in the saved report.</p>'
                             + ''.join(paragraphs) + table + '</article>')
    if kind in {'credit', 'one-desk'}:
        index = next((i for i, (_, heading, _) in enumerate(sections)
                      if re.fullmatch(r'Credit Review Judge', heading, re.I)), None)
        if index is not None:
            level, _, introduction = sections[index]
            parts = []
            warning = ('<p><strong>Source-check warning:</strong> Some claims in this assessment need review. Claims marked unverified did not pass their source checks.</p>'
                       if re.search(r'source checks|unverified|failed', introduction, re.I) else '')
            for child_level, heading, body in sections[index + 1:]:
                if child_level <= level:
                    break
                if re.fullmatch(r'What supports this view|What this view questions', heading, re.I) and body.strip():
                    parts.append('<h4>' + html.escape(heading) + '</h4>' + _render_markdown(body))
            if parts:
                cards.append('<article><h3>Credit: what the financial evidence means</h3>'
                             '<p class="muted">The simulated credit judge weighs financial strengths and pressures; this is not a credit rating or a forecast of default.</p>'
                             + warning + ''.join(parts) + '</article>')
    if not cards:
        _add_data_issue(issues, 'Financial analyst interpretation', 'the saved report did not contain an extractable financial interpretation.')
        return ''
    return ('<section class="panel financial-analysis" id="financial-analysis" tabindex="-1" aria-label="Financial interpretation"><div class="section-kicker">ANALYST INTERPRETATION</div>'
            '<h2>AI analysis of the financial evidence</h2>' + ''.join(cards) + '</section>')

def _analyst_outlook(report: 'str') -> 'str':
    """Show saved forward-looking analysis without inventing a forecast."""
    sections = _sections(report)
    decision = next((body for _, heading, body in sections if re.fullmatch(r'Effect on the overall decision', heading, re.I) and body.strip()), '')
    summary = '\n'.join(line.strip() for line in decision.splitlines() if line.strip().startswith(('- ', '* ')))
    summary_label = 'Saved macro and news decision assessment'
    if not summary:
        recommendation, thesis = _recommendation(report)
        if thesis:
            summary = '**' + recommendation + '** — ' + thesis
            summary_label = 'Saved equity advisor’s assessment'
    if not summary:
        for index, (level, heading, _) in enumerate(sections):
            if re.fullmatch(r'Credit Review Judge', heading, re.I):
                for child_level, child_heading, body in sections[index + 1:]:
                    if child_level <= level:
                        break
                    if re.fullmatch(r'In plain English', child_heading, re.I) and body.strip():
                        summary = body.strip()
                        summary_label = 'Saved credit judge’s assessment'
                        break
                break
    selected = {}
    credit_warning = ''
    if summary:
        for label, pattern, limit in (
            ('Company developments and their possible effects', r'^Company developments and implications$', 3),
            ('Macro conditions and valuation', r'^Macro transmission$', 2),
            ('What could change the view', r'^(?:What could change the view|Catalysts, risks, and scenarios)$', 2),
        ):
            for index, (_, heading, body) in enumerate(sections):
                if not re.fullmatch(pattern, heading, re.I):
                    continue
                bullets = [line.strip() for line in body.splitlines()
                           if line.strip().startswith(('- ', '* '))
                           and not re.search(r'unsupported (?:numeric )?claim removed', line, re.I)]
                if bullets:
                    selected[index] = (label, bullets[:limit])
                    break
        judge_index = next((i for i, (_, heading, _) in enumerate(sections)
                            if re.fullmatch(r'Credit Review Judge', heading, re.I)), None)
        if judge_index is not None:
            judge_level, _, judge_intro = sections[judge_index]
            if re.search(r'source checks|unverified|failed', judge_intro, re.I):
                credit_warning = ' Some credit judge claims require source checks; retain the warnings attached to them.'
            for index in range(judge_index + 1, len(sections)):
                child_level, child_heading, body = sections[index]
                if child_level <= judge_level:
                    break
                labels = {'What supports this view': 'Credit strengths and evidence',
                          'What this view questions': 'Credit pressures and challenges',
                          'What could change': 'What could change the credit view',
                          'What we still need to know': 'Open credit questions'}
                if child_heading not in labels:
                    continue
                bullets = [line.strip() for line in body.splitlines()
                           if line.strip().startswith(('- ', '* '))
                           and not re.search(r'unsupported (?:numeric )?claim removed', line, re.I)]
                if bullets:
                    selected[index] = (labels[child_heading], bullets[:2])
    blocks = []
    for index, (_, heading, body) in enumerate(sections):
        if not re.search(r'^(Future Developments and Strategic Recommendations|Business Strategy & Outlook|Market Positioning and Growth Outlook|Possible future pressure|Effect on the overall decision|Company developments and implications|Macro transmission|Industry and competitive dynamics|Bull and bear cases|Catalysts, risks, and scenarios|What could change the view)$', heading, re.I):
            continue
        lines = [line for line in body.splitlines()
                 if line.strip() and not re.search(r'unsupported (?:numeric )?claim removed|^\s*<!--|regional anecdote', line, re.I)
                 and line.strip() not in (selected.get(index, ('', []))[1])]
        if re.fullmatch(r'Effect on the overall decision', heading, re.I) and summary:
            lines = [line for line in lines if line.strip() not in summary.splitlines()]
        if not lines:
            continue
        blocks.append('<article class="outlook-block"><h3>' + html.escape(heading) + '</h3>'
                      + _render_markdown('\n'.join(lines)) + '</article>')
    if not blocks and not selected and not decision:
        return ''
    summary_warning = credit_warning
    summary_html = ('<div class="outlook-summary"><h3>AI analyst summary</h3><p class="muted">'
                    + html.escape(summary_label) + '; this is a judgment, not a verified forecast.' + html.escape(summary_warning) + '</p>'
                    + _render_markdown(summary)
                    + ''.join('<h4>' + html.escape(label) + '</h4>' + _render_markdown('\n'.join(bullets))
                              for label, bullets in selected.values()) + '</div>') if summary else ''
    return ('<section class="panel outlook" id="outlook" tabindex="-1" aria-labelledby="outlook-title"><div class="section-kicker">FORWARD VIEW</div>'
            '<h2 id="outlook-title">Outlook &amp; developments</h2>'
            '<p class="muted">Analysis and evidence saved by the desk. Macro and news interpretations are AI judgments; source references were checked, but individual claims and their decision impact were not independently verified. Future outcomes are uncertain.</p>'
            + summary_html + ''.join(blocks) + '</section>')

def _source_links(report: 'str') -> 'list[tuple[str, str]]':
    result, seen = [], set()
    for match in re.finditer('https?://[^\\s)<>]+', report):
        url = match.group(0).rstrip('.,;]')
        if url in seen:
            continue
        seen.add(url)
        parts = urlsplit(url)
        result.append((f'{parts.netloc}{parts.path[:50]}', url))
        if len(result) >= 16:
            break
    return result

def _json_for_script(data: 'dict') -> 'str':
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026').replace(' ', '\\u2028').replace(' ', '\\u2029')

def _five_year_section(directories: 'list[Path]') -> 'str':
    """The five-year table that code built from SEC company facts, when the run saved one."""
    data, _ = _find_json(directories, 'five_year.json')
    if not data:
        return ''
    from equity_desk.five_year import HEADING, render_markdown
    from equity_desk.five_year_note import render_markdown as render_note
    note_log, _ = _find_json(directories, 'five_year_note.json')
    body = render_note((note_log or {}).get('result')) + render_markdown(data).removeprefix(HEADING).strip()
    return ('<section class="panel five-year" aria-labelledby="five-year-title"><h2 id="five-year-title" tabindex="-1">'
            'Five-year history</h2><div class="table-scroll">' + _render_markdown(body) + '</div></section>')


def _render_markdown(markdown: 'str') -> 'str':
    markdown = re.sub(r'(?s)<!--.*?-->', '', markdown)
    markdown = re.sub(r'(?i)The filings do not disclose a complete debt schedule\s*\(see missing values in E\d+/E\d+\)',
                      'The automatic review did not establish all debt components from the available filing data', markdown)
    markdown = re.sub(r'(?i)Insight:\s*unavailable; no sourced (?:financial|investment) insight was supplied\.?', '', markdown)
    markdown = re.sub('!\\[([^\\]]*)\\]\\([^)]*\\)', '\\1', markdown)
    tokens = MARKDOWN.parse(markdown)
    for token in tokens:
        for child in token.children or []:
            if child.type != 'link_open':
                continue
            href = child.attrGet('href') or ''
            scheme = urlsplit(href).scheme.casefold()
            if scheme and scheme not in {'http', 'https', 'mailto'}:
                child.attrSet('href', '#')
                continue
            if href.startswith('#'):
                continue
            child.attrSet('target', '_blank')
            child.attrSet('rel', 'noopener noreferrer')
    return MARKDOWN.renderer.render(tokens, MARKDOWN.options, {})

def _money(value, decimals=2) -> 'str':
    number = _decimal(value)
    if number is not None:
        return f'USD {number:,.{decimals}f}'
    return 'Unavailable'

def _chart_svg(series: 'dict') -> 'str':
    observations = series['observations']
    values = [_decimal(row['value']) for row in observations]
    largest = max(abs(value) for value in values)
    # Both bars use the same zero baseline and scale, including negative values.
    aria = html.escape('; '.join(f"{row['period']}: {row['value']} {series['unit']}" for row in observations), quote=True)
    out = [f'<svg class="spark comparison-bars" viewBox="0 0 480 115" role="img" aria-label="{html.escape(series["label"], quote=True)}: {aria}">',
           f'<title>{html.escape(series["label"])}: prior and latest reported values</title>',
           '<line x1="260" y1="12" x2="260" y2="96" class="axis"/><text x="260" y="111" text-anchor="middle" class="bar-zero">0</text>']
    for i, (row, value) in enumerate(zip(observations, values)):
        length = float(abs(value) / largest) * 190 if largest else 0
        x = 260 - length if value < 0 else 260
        y = 22 + i * 42
        label = html.escape(f"{row['period']}: {row['value']} {series['unit']}; filed {row.get('filed')}", quote=True)
        out.append(f'<text x="4" y="{y + 15}" class="bar-label">{"Earlier" if i == 0 else "Latest"}</text>')
        out.append(f'<rect x="{x:.2f}" y="{y}" width="{length:.2f}" height="22" class="bar {"bar-prior" if i == 0 else "bar-current"}" tabindex="0" aria-label="{label}"><title>{label}</title></rect>')
    out.append('</svg>')
    return ''.join(out)

def _chart_change(series: 'dict') -> 'str':
    prior, current = (_decimal(row['value']) for row in series['observations'])
    delta = current - prior
    unit = series['unit']
    direction = 'Increased' if delta > 0 else 'Decreased' if delta < 0 else 'No change'
    absolute = abs(delta)
    if unit == 'USD' and absolute >= Decimal('1000000000'):
        amount = f'about USD {absolute / Decimal("1000000000"):,.2f} billion'
    elif unit == 'USD' and absolute >= Decimal('1000000'):
        amount = f'about USD {absolute / Decimal("1000000"):,.2f} million'
    else:
        amount = f'{absolute:,.2f} {unit}'
    if delta == 0:
        description = 'No change between these reported values.'
    else:
        description = f'{direction} by {amount}.'
    if prior > 0 and current >= 0:
        percent = delta / prior * Decimal('100')
        description += f' Change from earlier value: {percent:+,.1f}%.'
    elif prior <= 0:
        description += ' A percentage change is omitted because the earlier value is zero or negative.'
    else:
        description += ' A percentage change is omitted because the values cross zero.'
    return description

def _chart_cards(charts: 'list[dict]') -> 'str':
    if not charts:
        return ''
    cards = []
    for series in charts:
        rows = []
        for row in series['observations']:
            if row.get('source_url'):
                source = f'<a href="{html.escape(row['source_url'], quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(row.get('form') or 'SEC filing')}, filed {html.escape(row.get('filed') or 'date unavailable')}</a>'
            else:
                source = ''
            exact_value = format(_decimal(row['value']), ',f')
            rows.append('<tr><th scope="row">' + html.escape(row['period']) + '</th><td>' + html.escape(exact_value) + ' ' + html.escape(series['unit']) + '</td><td>' + source + '</td></tr>')
        cards.append('<article class="chart-card"><h3>' + html.escape(series['label']) + '</h3><p class="chart-insight">' + html.escape(_chart_change(series)) + '</p>' + _chart_svg(series) + '<table><caption>Reported values and filing sources</caption><thead><tr><th>Period</th><th>Exact value</th><th>Source</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></article>')
        continue
    return '<section class="panel" aria-labelledby="charts-title"><h2 id="charts-title" tabindex="-1">Comparable dated values</h2><p>Compare two reported periods. Bars share a zero baseline within each chart; charts use separate scales. Percentage change is (latest − earlier) ÷ earlier × 100. The tables show the exact dates, values and filing sources.</p><div class="charts">' + ''.join(cards) + '</div></section>'

def _add_data_issue(issues: 'list[str]', label: 'str', reason: 'str') -> 'None':
    item = f'{label}: {reason}'
    if item not in issues:
        issues.append(item)

def _data_issue_appendix(issues: 'list[str]') -> 'str':
    if not issues:
        return ''
    items = ''.join(f'<li>{html.escape(item)}</li>' for item in issues)
    return (
        '<section class="panel data-issues" aria-labelledby="data-issues-title">'
        '<h2 id="data-issues-title" tabindex="-1">Appendix: Items not computed</h2>'
        '<p>The following items need more information or review before they can be shown reliably.</p>'
        f'<ul>{items}</ul></section>'
    )

def _price_section(data: 'dict | None', recommendation: 'str', issues: 'list[str]') -> 'str':
    if not data:
        return ''
    baseline = float(_decimal(data['baseline_price_usd']))
    low_case = float(_decimal(data['low_case_value_per_share_usd']))
    low, high = max(0.01, baseline * 0.25), max(baseline * 2, baseline + 1)
    multiple = float(_decimal(data.get('safety_price_multiple')) or Decimal('0.85'))
    liquidity, unknowns = data.get('liquidity_supported'), data.get('no_material_unknowns')
    baseline_result = price_scenario(baseline, low_case, liquidity, unknowns, multiple)
    margin = _decimal(baseline_result.get('margin_of_safety_percent'))
    metrics = [
        '<div><span>Margin of safety</span><strong id="mos-output">' + (f'{margin:.2f}%' if margin is not None else '') + '</strong></div>',
        '<div><span>Worksheet view</span><strong id="view-output">' + html.escape(baseline_result['view']) + '</strong></div>',
    ]
    conviction_available = False in (liquidity, unknowns) or (liquidity is not None and unknowns is not None)
    if conviction_available:
        metrics.append('<div><span>Worksheet conviction</span><strong id="conviction-output">' + html.escape(baseline_result['conviction']) + '</strong></div>')
    else:
        _add_data_issue(issues, 'Worksheet conviction', 'it depends on worksheet conditions that were not fully available.')
    rules = [
        '<li>Margin of safety = (low-case value per share - assumed price) / assumed price × 100.</li>',
        '<li>View is “more than price” when margin is above 0%; otherwise it is “less than price.”</li>',
        '<li>Price condition: assumed price ≤ ' + f'{multiple * 100:.1f}' + '% of low-case value per share.</li>',
    ]
    if liquidity is not None:
        detail = ''
        if data.get('client_purchase_size_usd') is not None and data.get('median_daily_dollar_volume_usd') is not None:
            participation = _decimal(data.get('max_volume_participation')) or Decimal('0.10')
            maximum = _decimal(data['median_daily_dollar_volume_usd']) * participation
            detail = f' Client purchase {_money(data["client_purchase_size_usd"])}; maximum under the worksheet rule {_money(maximum)}.'
        rules.append('<li>Liquidity condition: saved worksheet status ' + html.escape(_status(liquidity)) + '.' + html.escape(detail) + '</li>')
    else:
        _add_data_issue(issues, 'Liquidity condition', 'the saved worksheet did not establish whether the purchase size met its liquidity rule.')
    if unknowns is not None:
        rules.append('<li>No material unknowns condition: saved worksheet status ' + html.escape(_status(unknowns)) + '.</li>')
    else:
        _add_data_issue(issues, 'Material unknowns condition', 'the saved worksheet did not establish whether material unknowns remained.')
    if conviction_available:
        rules.append('<li>Any failed condition gives low conviction. High conviction requires all three conditions to pass.</li>')
    locked = ''
    if recommendation != 'Unavailable in this report':
        locked = '<div class="locked-rec"><strong>Saved analyst recommendation:</strong> <span data-recommendation-locked="true">' + html.escape(recommendation) + '</span> <span>(unchanged)</span></div>'
    return (
        '<section class="panel" aria-labelledby="price-title"><h2 id="price-title" tabindex="-1">Share price scenario</h2>'
        '<p><strong>Try a different share price:</strong> Move the slider to see how the worksheet’s low-case value compares with the price you choose. The low-case value stays fixed. The saved analyst recommendation does not change.</p>'
        '<p><strong>How to read the results:</strong> Margin of safety is the percentage difference between the low-case value and your chosen price, divided by your chosen price. A positive number means the low-case value is above that price; a negative number means it is below. Worksheet conviction applies the saved price, liquidity and uncertainty rules; it is not a prediction of returns.</p>'
        + ('<p>The valuation uses a historical weighted-average diluted share count as a proxy. It may omit securities and later share-count changes, so the result is an estimate.</p>' if data.get('share_proxy') else '')
        + locked
        + '<label for="share-price">Assumed share price (USD per share)</label>'
        + '<div class="slider-row"><input id="share-price" type="range" min="' + f'{low:.2f}' + '" max="' + f'{high:.2f}' + '" step="0.01" value="' + f'{baseline:.2f}' + '" aria-describedby="price-help">'
        + '<output id="share-price-output" for="share-price">' + '$' + f'{baseline:,.2f}' + '</output></div>'
        + '<p id="price-help">Saved dated market price on ' + html.escape(data['price_date']) + ': <strong>' + '$' + f'{baseline:,.2f}' + '</strong>. Low-case value per share: <strong>' + '$' + f'{low_case:,.2f}' + '</strong>.</p>'
        + '<div class="metrics-grid">' + ''.join(metrics) + '</div><details><summary>View and conviction rules</summary><ul>'
        + ''.join(rules) + '</ul></details></section>'
    )

def _credit_section(data: 'dict | None', issues: 'list[str]') -> 'str':
    if not data:
        return ''
    cash, debt = _decimal(data.get('cash_usd')), _decimal(data.get('defined_debt_usd'))
    prior_cash, prior_debt = _decimal(data.get('prior_cash_usd')), _decimal(data.get('prior_defined_debt_usd'))
    if cash is None:
        _add_data_issue(issues, 'Cash stress control', 'the saved filings did not provide a usable cash baseline.')
    if debt is None:
        _add_data_issue(issues, 'Defined-debt stress control', 'the saved report did not establish its defined-debt measure.')
    if cash is None and debt is None:
        return ''

    metadata = []
    for key, label in (('latest_form', 'form'), ('latest_period_end', 'period ended'), ('latest_filed', 'filed')):
        value = data.get(key)
        if value:
            metadata.append(f'{label} {html.escape(str(value))}')
        else:
            _add_data_issue(issues, f'Latest filing {label}', 'the saved SEC facts did not include it.')
    baseline_line = '<p>Latest reported baseline: ' + '; '.join(metadata) + '.</p>' if metadata else ''
    source_line = ''
    if data.get('latest_source_url'):
        source_line = '<p><a href="' + html.escape(data['latest_source_url'], quote=True) + '" target="_blank" rel="noopener noreferrer">Open the latest source filing</a></p>'
    else:
        _add_data_issue(issues, 'Latest SEC source link', 'the saved facts did not include a source accession.')
    previous_line = ''
    if data.get('prior_period_end'):
        previous_text = 'Previous comparable filing period ended ' + html.escape(str(data['prior_period_end']))
        if data.get('prior_source_url'):
            previous_text += ' · <a href="' + html.escape(data['prior_source_url'], quote=True) + '" target="_blank" rel="noopener noreferrer">Open source filing</a>'
        else:
            _add_data_issue(issues, 'Prior-period SEC source link', 'the saved facts did not include a source accession.')
        previous_line = '<p>' + previous_text + '.</p>'
    else:
        _add_data_issue(issues, 'Prior-period comparison', 'a comparable prior filing period was not available.')

    controls, metrics, detail_items = [], [], []
    if cash is not None:
        controls.append('<div><label for="cash-decline">Cash decline scenario (0% to 100%)</label><div class="slider-row"><input id="cash-decline" type="range" min="0" max="100" step="1" value="0" aria-describedby="stress-note"><output id="cash-decline-output" for="cash-decline">0%</output></div></div>')
        cash_text = html.escape(_money(cash / Decimal('1000000')) + ' million')
        metrics.append('<div><span>Stressed cash (USD millions)</span><strong id="stressed-cash">' + cash_text + '</strong></div>')
        detail_items.extend(('<li>Reported cash: ' + cash_text + '.</li>', '<li>Stressed cash = reported cash × (1 - cash decline percentage).</li>'))
    if debt is not None:
        controls.append('<div><label for="debt-increase">Defined-debt increase scenario (0% to 100%)</label><div class="slider-row"><input id="debt-increase" type="range" min="0" max="100" step="1" value="0" aria-describedby="stress-note"><output id="debt-increase-output" for="debt-increase">0%</output></div></div>')
        debt_text = html.escape(_money(debt / Decimal('1000000')) + ' million')
        metrics.append('<div><span>Stressed defined debt (USD millions)</span><strong id="stressed-debt">' + debt_text + '</strong></div>')
        detail_items.extend(('<li>Reported defined debt: ' + debt_text + '.</li>', '<li>Stressed defined debt = reported defined debt × (1 + debt increase percentage).</li>'))
    if cash is not None and debt is not None:
        net_text = html.escape(_money((debt - cash) / Decimal('1000000')) + ' million')
        metrics.append('<div><span>Stressed defined net debt (USD millions)</span><strong id="stressed-net-debt">' + net_text + '</strong></div>')
        detail_items.append('<li>Stressed defined net debt = stressed defined debt - stressed cash.</li>')
    else:
        _add_data_issue(issues, 'Defined net debt scenario', 'it requires both a usable cash baseline and a defined-debt baseline.')

    flags = []
    if data.get('cash_flag_available') and prior_cash is not None and cash is not None:
        flag = 'triggered: reported cash is below the prior reported balance' if cash < prior_cash else 'no flag: reported cash is not below the prior reported balance'
        flags.append('<li>Declining cash: <strong id="cash-flag">' + html.escape(flag) + '</strong></li>')
        prior_text = html.escape(_money(prior_cash / Decimal('1000000')) + ' million')
        detail_items.append('<li>Declining-cash check: stressed cash &lt; prior cash. Prior cash: ' + prior_text + '.</li>')
    else:
        _add_data_issue(issues, 'Declining-cash flag', 'current and comparable prior cash values with matching source evidence were not available.')
    if data.get('debt_flag_available') and prior_debt is not None and debt is not None:
        flag = 'triggered: reported defined debt is above the prior reported balance' if debt > prior_debt else 'no flag: reported defined debt is not above the prior reported balance'
        flags.append('<li>Rising defined debt: <strong id="debt-flag">' + html.escape(flag) + '</strong></li>')
        prior_text = html.escape(_money(prior_debt / Decimal('1000000')) + ' million')
        detail_items.append('<li>Rising-debt check: stressed defined debt &gt; prior defined debt. Prior defined debt: ' + prior_text + '.</li>')
    else:
        _add_data_issue(issues, 'Rising defined-debt flag', 'current and comparable prior defined-debt values with matching source evidence were not available.')
    flags_html = ''
    if flags:
        flags_html = '<h3>Related directional flags</h3><p>These checks use the report’s own direction rules and prior reported balances. They do not measure severity.</p><ul>' + ''.join(flags) + '</ul>'
    details_html = '<details><summary>Reported balances and scenario formulas</summary><ul>' + ''.join(detail_items) + '</ul></details>' if detail_items else ''
    return (
        '<section class="panel" aria-labelledby="credit-title"><h2 id="credit-title" tabindex="-1">Credit stress scenarios</h2>'
        '<p id="stress-note"><strong>Explore a what-if:</strong> Move a slider to see what the reported balances would look like if cash fell or defined debt rose by the percentage you choose. Start at 0% for the saved balance. For example, a 20% cash decline leaves 80% of reported cash. These are illustrations, not forecasts or credit ratings.</p>'
        '<p><strong>How to read the results:</strong> Defined debt is the limited debt measure used in the report; it may exclude other obligations. Defined net debt is defined debt minus cash. A negative number means cash exceeds this limited debt measure, not that the company has no debt. Directional flags compare the scenario with the prior reported balance; they do not measure how severe a change is.</p>'
        + baseline_line + source_line + previous_line
        + '<div class="scenario-controls">' + ''.join(controls) + '</div><div class="metrics-grid">'
        + ''.join(metrics) + '</div>' + flags_html + details_html + '</section>'
    )

def strip_leading_brief_link(report: 'str') -> 'str':
    report = report.lstrip()
    if ANCHOR_RE.match(report):
        return ANCHOR_RE.sub('', report, count=1).lstrip()
    return report

def _brief_anchor(report: 'str') -> 'str':
    report = strip_leading_brief_link(report)
    return '<a href="' + quote(BRIEF_NAME, safe='._-') + '" target="_blank" rel="noopener noreferrer">Open interactive investor brief</a> ' + BRIEF_MARKER + '\n\n' + report

def prefix_brief_link(markdown: 'str', prefix: 'str') -> 'str':
    '''Prefix the generated brief link when an appendix is inlined in One Desk.'''

    return ANCHOR_RE.sub((lambda match: match.group(0).replace(match.group(1), prefix.rstrip('/') + '/' + match.group(1))), markdown)

def _legacy_brief_html(report: 'str', report_path: 'Path', kind: 'str', directories: 'list[Path]') -> 'str':
    facts, _ = _find_json(directories, 'facts.json', (lambda row: 'concepts' in row))
    credit_facts, credit_dir = _find_json(directories, 'facts.json', (lambda row: 'metrics_by_filing' in row))
    credit_calculations = _load_json(credit_dir, 'calculations.json') if credit_dir else None
    credit_flags = _load_json(credit_dir, 'financial_flags.json') if credit_dir else None
    rules = _worksheet_rules()
    worksheet = _worksheet_text(report, directories) or ''
    price_data = _price_inputs(worksheet, rules)
    stress_data = _credit_scenario(credit_facts, credit_calculations, credit_flags)
    company_data = facts or credit_facts
    company = (company_data or {}).get('company') or {}
    title_match = re.search('(?im)^#\\s+(?:Credit Challenge Desk:\\s*)?(.+?)\\s+\\(([A-Z0-9][A-Z0-9.\\-]{0,14})\\)\\s*$', report)
    company_name = str(company.get('name') or (title_match.group(1) if title_match else 'Company unavailable'))
    ticker = str(company.get('ticker') or (title_match.group(2) if title_match else 'Unavailable'))
    date_match = re.search('(?im)^\\*\\*Analysis date:\\*\\*\\s*(\\d{4}-\\d{2}-\\d{2})\\s*$|^Analysis date:\\s*(\\d{4}-\\d{2}-\\d{2})\\s*$', report)
    if date_match:
        pass
    analysis_date = (date_match.group(1) or date_match.group(2)) if date_match else 'Analysis date unavailable'
    recommendation, thesis = _recommendation(report)
    sections = _sections(report)
    resolution = _resolution(report, kind, recommendation, thesis)
    bottom_line = credit_bottom_line(credit_calculations, credit_flags) if kind == 'credit' else ''
    if bottom_line:
        resolution = bottom_line
    question = _question(report, worksheet, kind, recommendation)
    risks, evidence = _risks(report), _evidence(report)
    charts = _equity_charts(facts) + _credit_charts(credit_facts, credit_calculations)
    sources = _source_links(report)
    if recommendation != 'Unavailable in this report':
        situation = f'{company_name} ({ticker}); analysis date {analysis_date}. The brief shows the recommendation saved in the report.'
    else:
        situation = f'{company_name} ({ticker}); analysis date {analysis_date}. This brief summarizes the saved {kind.replace('-', ' ')} report.'
    complication = risks[0] if risks else 'Unavailable in the saved report.'
    evidence_html = ''.join(('<details class="evidence"><summary>' + html.escape(heading or 'Saved evidence') + '</summary>' + _render_markdown(body) + '</details>' for heading, body in evidence))
    evidence_html = evidence_html or '<p>Unavailable in the saved report.</p>'
    risk_html = '<ul>' + ''.join(('<li>' + html.escape(item) + '</li>' for item in risks)) + '</ul>' if risks else '<p>Unavailable in the saved report.</p>'
    source_html = ''.join(('<li><a href="' + html.escape(url, quote=True) + '" target="_blank" rel="noopener noreferrer">' + html.escape(label) + '</a></li>' for label, url in sources))
    source_html = '<ul class="source-list">' + source_html + '</ul>' if source_html else '<p>Unavailable in the saved report.</p>'
    calc_details = []
    if worksheet:
        calculation_text = _section_text(_sections(worksheet), 'Owner cash flow and value range|Debt and parent|Liquidity|Live release view|Not known')
        if calculation_text:
            calc_details.append('<details><summary>Worksheet calculations and inputs</summary>' + _render_markdown(calculation_text[:18000]) + '</details>')
    if credit_facts:
        credit_text = _section_text(sections, 'What the filings show|Financial flags|Credit interpretation')
        if credit_text:
            calc_details.append('<details><summary>Credit calculations and reported flags</summary>' + _render_markdown(credit_text[:18000]) + '</details>')
    calc_html = ''.join(calc_details) or '<p>Unavailable in the saved report.</p>'
    appendix = quote(report_path.name, safe='._-')
    type_label = {'equity': 'Equity report', 'credit': 'Credit report', 'one-desk': 'One Desk report'}.get(kind, 'Investor report')
    script_data = _json_for_script({'priceScenario': price_data, 'creditScenario': stress_data})
    css = ':root{color-scheme:light;--ink:#172534;--muted:#536476;--line:#d5dde5;--surface:#fff;--wash:#f2f6f9;--accent:#155e75;--accent2:#d97706}*{box-sizing:border-box}body{margin:0;background:var(--wash);color:var(--ink);font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}header{padding:2.4rem max(1rem,calc((100vw - 1120px)/2));background:#123244;color:#fff}header .eyebrow{font-size:.82rem;letter-spacing:.12em;text-transform:uppercase;color:#b7d9e4}h1{line-height:1.12;margin:.35rem 0;font-size:clamp(2rem,5vw,3.3rem)}header p{margin:.35rem 0;color:#e4eef2}a{color:#075985;text-underline-offset:3px}header a{color:#d9f0ff}.wrap{max-width:1120px;margin:1.25rem auto;padding:0 1rem}.scqr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.9rem}.panel,.scqr article,.chart-card{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:1rem 1.15rem;box-shadow:0 2px 7px #1232440d}.scqr article{border-top:4px solid var(--accent)}h2{font-size:1.3rem;margin:.1rem 0 .7rem}h3{font-size:1.05rem;margin:.8rem 0 .4rem}.panel{margin:1rem 0}.muted,small{color:var(--muted)}.pill{display:inline-block;border:1px solid #aac5d1;border-radius:999px;padding:.2rem .65rem;margin:.35rem .3rem .1rem 0;font-size:.9rem}.locked-rec{padding:.7rem;background:#eef6f8;border-left:4px solid var(--accent);margin:.8rem 0}label{display:block;font-weight:650;margin-top:.7rem}.slider-row{display:flex;align-items:center;gap:1rem}.slider-row input{width:100%;accent-color:var(--accent)}output{font-variant-numeric:tabular-nums;font-weight:700;min-width:7rem;text-align:right}.metrics-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.7rem;margin:1rem 0}.metrics-grid>div{background:#f2f6f9;border:1px solid var(--line);border-radius:10px;padding:.8rem}.metrics-grid span{display:block;font-size:.85rem;color:var(--muted)}.metrics-grid strong{display:block;margin-top:.25rem;font-size:1.08rem;overflow-wrap:anywhere}details{border-top:1px solid var(--line);padding:.65rem 0;margin-top:.5rem}summary{cursor:pointer;font-weight:650}summary:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid #f59e0b;outline-offset:3px}.charts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem}.chart-card{box-shadow:none}.spark{width:100%;height:auto;overflow:visible}.axis{stroke:#9eacb8;stroke-width:1}.trend{fill:none;stroke:var(--accent);stroke-width:3}.point{fill:var(--accent2);stroke:#fff;stroke-width:2;cursor:help}.point:focus{stroke:#172534;stroke-width:4}.chart-card table{width:100%;border-collapse:collapse;font-size:.87rem}.chart-card caption{text-align:left;font-weight:650;margin:.35rem 0}.chart-card th,.chart-card td{border-bottom:1px solid var(--line);padding:.4rem;text-align:left;vertical-align:top;overflow-wrap:anywhere}.scenario-controls{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}.source-list{columns:2}.footer{font-size:.9rem;color:var(--muted);margin:1.5rem 0 2.5rem}ul{padding-left:1.35rem}li{margin:.35rem 0}blockquote{border-left:3px solid var(--line);padding-left:.8rem;color:var(--muted)}@media(max-width:720px){.wrap{margin:.7rem auto}.scqr,.charts,.scenario-controls{grid-template-columns:1fr}.metrics-grid{grid-template-columns:1fr}.slider-row{align-items:flex-start;flex-direction:column;gap:.3rem}.slider-row output{text-align:left}.source-list{columns:1}header{padding:1.5rem 1rem}.chart-card{padding:.8rem}.chart-card table{font-size:.78rem}}'
    js = "(() => {\nconst data=JSON.parse(document.getElementById('brief-data').textContent);\nconst fmtUsd=value=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2}).format(value);\nconst fmtPct=value=>Number.isFinite(value)?value.toFixed(2)+'%':'Unavailable';\nconst fmtMillions=value=>Number.isFinite(value)?(value/1000000).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})+' million':'Unavailable';\nconst renderPrice=()=>{const s=data.priceScenario,slider=document.getElementById('share-price');if(!s||!slider)return;const price=Number(slider.value),low=Number(s.low_case_value_per_share_usd);document.getElementById('share-price-output').textContent=fmtUsd(price);const valid=Number.isFinite(price)&&price>0&&Number.isFinite(low),margin=valid?(low-price)/price*100:NaN,view=valid?(margin>0?'more than price':'less than price'):'not computed',pricePass=valid?price<=Number(s.safety_price_multiple)*low:null,states=[pricePass,s.liquidity_supported,s.no_material_unknowns],conviction=states.includes(false)?'low':states.every(value=>value===true)?'high':'not computed';document.getElementById('mos-output').textContent=fmtPct(margin);document.getElementById('view-output').textContent=view;document.getElementById('conviction-output').textContent=conviction;};\nconst renderCredit=()=>{const s=data.creditScenario;if(!s)return;const cashSlider=document.getElementById('cash-decline'),debtSlider=document.getElementById('debt-increase'),cashPct=cashSlider?Number(cashSlider.value):0,debtPct=debtSlider?Number(debtSlider.value):0,cash=s.cash_usd===null?NaN:Number(s.cash_usd)*(1-cashPct/100),debt=s.defined_debt_usd===null?NaN:Number(s.defined_debt_usd)*(1+debtPct/100),cashOutput=document.getElementById('cash-decline-output'),debtOutput=document.getElementById('debt-increase-output');if(cashOutput)cashOutput.textContent=cashPct+'%';if(debtOutput)debtOutput.textContent=debtPct+'%';document.getElementById('stressed-cash').textContent=fmtMillions(cash);document.getElementById('stressed-debt').textContent=fmtMillions(debt);document.getElementById('stressed-net-debt').textContent=Number.isFinite(cash)&&Number.isFinite(debt)?fmtMillions(debt-cash):'Unavailable';const priorCash=s.prior_cash_usd===null?NaN:Number(s.prior_cash_usd),priorDebt=s.prior_defined_debt_usd===null?NaN:Number(s.prior_defined_debt_usd);document.getElementById('cash-flag').textContent=s.cash_flag_available&&Number.isFinite(cash)&&Number.isFinite(priorCash)?(cash<priorCash?'triggered: stressed cash is below the prior reported balance':'no flag: stressed cash is not below the prior reported balance'):'Unavailable';document.getElementById('debt-flag').textContent=s.debt_flag_available&&Number.isFinite(debt)&&Number.isFinite(priorDebt)?(debt>priorDebt?'triggered: stressed defined debt is above the prior reported balance':'no flag: stressed defined debt is not above the prior reported balance'):'Unavailable';};\n['share-price','cash-decline','debt-increase'].forEach(id=>{const node=document.getElementById(id);if(node)node.addEventListener('input',id==='share-price'?renderPrice:renderCredit);});renderPrice();renderCredit();\n})();"
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'unsafe-inline\'; img-src \'none\'; connect-src \'none\'; object-src \'none\'; base-uri \'none\'"><title>' + html.escape(company_name + ' investor brief') + '</title><style>' + css + '</style></head><body><header><div class="eyebrow">' + html.escape(type_label) + '</div><h1>' + html.escape(company_name) + ' (' + html.escape(ticker) + ')</h1><p>Analysis date: ' + html.escape(analysis_date) + '</p><p><span class="pill">Saved recommendation: ' + html.escape(recommendation) + '</span></p><p><a href="' + appendix + '" target="_blank" rel="noopener noreferrer">Open the full Markdown appendix in a new tab</a></p></header><main class="wrap"><section class="scqr" aria-label="Situation, Complication, Question, Resolution"><article><h2>Situation</h2><p>' + html.escape(situation) + '</p></article><article><h2>Complication</h2><p>' + html.escape(complication) + '</p></article><article><h2>Question</h2><p>' + html.escape(question) + '</p></article><article><h2>Resolution</h2><p>' + html.escape(resolution) + '</p></article></section><section class="panel"><h2>Brief summary</h2><p>' + html.escape(resolution) + '</p></section>' + (_price_section(price_data, recommendation) if kind in {'equity', 'one-desk'} else '') + (_credit_section(stress_data) if kind in {'credit', 'one-desk'} else '') + _chart_cards(charts) + '<section class="panel"><h2>Key evidence</h2>' + evidence_html + '</section>' + '<section class="panel"><h2>Risks and evidence gaps</h2>' + risk_html + '</section>' + '<section class="panel"><h2>Calculation details</h2>' + calc_html + '</section>' + '<section class="panel"><h2>Source links</h2>' + source_html + '</section>' + '<p class="footer">This brief summarizes the saved report. Read the Markdown appendix for verification tables, source logs, and unresolved evidence.</p></main>' + '<script id="brief-data" type="application/json">' + script_data + '</script><script>' + js + '</script></body></html>\n'

@lru_cache(maxsize=1)
def _brief_css() -> 'str':
    return r'''
    :root{color-scheme:light;--ink:#172a35;--muted:#62737d;--line:#dce4e5;--accent:#1b685d;--paper:#fff;--bg:#f3f6f5;--gold:#c68342}
    *{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 system-ui,-apple-system,Segoe UI,sans-serif}
    a{color:#176a60;text-decoration-thickness:1px;text-underline-offset:3px}a:hover{color:#123d38}h1,h2,h3,h4,p{margin-top:0}h1,h2,h3{letter-spacing:-.025em}h1{font-size:clamp(2rem,4.5vw,3.35rem);line-height:1.1;margin:.25rem 0}.eyebrow,.section-kicker{font-size:.7rem;font-weight:750;letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}
    header{background:#fff;border-top:5px solid var(--accent);border-bottom:1px solid var(--line);padding:1.3rem max(1.25rem,calc((100vw - 1200px)/2)) 1.6rem}header .masthead{display:flex;justify-content:space-between;align-items:center;gap:1rem;border-bottom:1px solid var(--line);padding-bottom:.85rem;margin-bottom:1.35rem}header .brand{font-size:.78rem;letter-spacing:.13em;text-transform:uppercase;font-weight:800;color:#254c49}header .eyebrow{color:var(--muted)}header .heading-row{display:flex;justify-content:space-between;align-items:end;gap:2rem}header p{margin:.25rem 0;color:var(--muted)}header .header-link{font-size:.85rem;font-weight:650}header .pill{display:inline-flex;align-items:center;gap:.45rem;border:1px solid #b8d8cf;border-radius:5px;padding:.55rem .8rem;background:#eef7f4;color:#185548;font-size:.84rem;font-weight:700}
    .wrap{max-width:1200px;margin:0 auto;padding:1.5rem 1.25rem 3rem}.summary-strip{display:flex;gap:0;border:1px solid var(--line);border-radius:8px;background:white;overflow:hidden;margin-bottom:1.5rem}.summary-strip>div{flex:1;min-width:0;padding:1rem 1.2rem;border-right:1px solid var(--line)}.summary-strip>div:last-child{border:0}.summary-strip span{display:block;color:var(--muted);font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;font-weight:700}.summary-strip strong{display:block;font-size:1.15rem;margin-top:.2rem;overflow-wrap:anywhere}
    .report-layout{display:grid;grid-template-columns:210px minmax(0,1fr);gap:2rem;align-items:start}.report-nav{position:sticky;top:1rem;padding:.5rem 0;color:var(--muted);font-size:.83rem}.report-nav strong{display:block;color:var(--ink);font-size:.72rem;letter-spacing:.1em;text-transform:uppercase;margin-bottom:.6rem}.report-nav a{display:block;padding:.4rem 0;color:#52716e;text-decoration:none}.report-nav a:hover{text-decoration:underline}.report-main{min-width:0}.panel,.scqr article{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:1.5rem 1.7rem;box-shadow:0 5px 24px #1f453b08}.panel{margin:0 0 1.15rem}.panel h2{font-size:1.45rem;line-height:1.25;margin:.2rem 0 .85rem}.panel h3{font-size:1.05rem;margin:1.25rem 0 .55rem}.panel h4{font-size:.92rem;margin:1rem 0 .35rem}.muted,small{color:var(--muted);font-size:.88rem}.panel p:last-child{margin-bottom:0}.panel li{margin:.45rem 0}.outlook-block+.outlook-block,.panel article+article{border-top:1px solid var(--line);margin-top:1.25rem;padding-top:.45rem}.outlook-block p,.outlook-block li{overflow-wrap:anywhere}
    .scqr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem;margin:0 0 1.15rem}.scqr article{padding:1.1rem 1.25rem;border-top:3px solid #a9cec2}.scqr h2{font-size:.72rem;letter-spacing:.09em;text-transform:uppercase;color:var(--accent);margin:0 0 .45rem}.scqr p{font-size:.92rem;margin:0}.locked-rec{padding:.8rem 1rem;background:#eef7f4;border-left:3px solid var(--accent);margin:.9rem 0}label{display:block;font-weight:700;margin:.9rem 0 .3rem}.slider-row{display:flex;align-items:center;gap:1rem}.slider-row input{width:100%;accent-color:var(--accent)}output{font-variant-numeric:tabular-nums;font-weight:700;min-width:7rem;text-align:right}.metrics-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.7rem;margin:1rem 0}.metrics-grid>div{background:#f4f8f7;border:1px solid var(--line);border-radius:6px;padding:.8rem}.metrics-grid span{display:block;font-size:.78rem;color:var(--muted)}.metrics-grid strong{display:block;margin-top:.2rem;overflow-wrap:anywhere}.scenario-controls{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
    details{border-top:1px solid var(--line);padding:.7rem 0;margin-top:.55rem}summary{cursor:pointer;font-weight:700}summary:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid #e0a44c;outline-offset:3px}.charts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem}.chart-card{border:1px solid var(--line);border-radius:7px;padding:.8rem;min-width:0;overflow:auto}.spark{width:100%;height:auto;overflow:visible}.axis{stroke:#9eacb8;stroke-width:1}.trend{fill:none;stroke:var(--accent);stroke-width:3}.point{fill:var(--gold);stroke:#fff;stroke-width:2}.point:focus{stroke:#172534;stroke-width:4}.chart-card table{width:100%;border-collapse:collapse;font-size:.8rem}.chart-card caption{text-align:left;font-weight:700}.chart-card th,.chart-card td{border-bottom:1px solid var(--line);padding:.4rem;text-align:left;vertical-align:top;overflow-wrap:anywhere}.source-list{columns:2;overflow-wrap:anywhere}.data-issues{border-left:3px solid #c99b63}.footer{font-size:.8rem;color:var(--muted);margin:1.5rem 0}ul{padding-left:1.3rem}blockquote{border-left:3px solid var(--line);padding-left:.8rem;color:var(--muted)}
    @media(max-width:780px){.report-layout{grid-template-columns:1fr;gap:.5rem}.report-nav{position:static;display:flex;gap:1rem;overflow:auto;white-space:nowrap}.report-nav strong{display:none}.report-nav a{padding:.3rem 0}.summary-strip{flex-wrap:wrap}.summary-strip>div{flex:1 1 45%;border-bottom:1px solid var(--line)}header .heading-row{align-items:start;flex-direction:column;gap:.6rem}.scqr,.charts,.scenario-controls{grid-template-columns:1fr}.metrics-grid{grid-template-columns:1fr}.panel{padding:1.2rem}.slider-row{align-items:flex-start;flex-direction:column;gap:.3rem}.slider-row output{text-align:left}.source-list{columns:1}}
    /* Editorial research layout: compact masthead, rules and a contents rail. */
    :root{--ink:#171b1e;--muted:#596268;--line:#c8cece;--accent:#145e60;--paper:#fff;--bg:#fff}
    body{font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.52;background:#fff;color:var(--ink)}
    header{max-width:1200px;margin:0 auto;padding:0 1.25rem;border:0;background:#fff}
    header .masthead{padding:.65rem 0 .45rem;margin:0;border-bottom:2px solid #202729;align-items:baseline}
    header .brand{font-size:.69rem;letter-spacing:.04em;color:#1b2528}header .eyebrow{font-size:.69rem;letter-spacing:.04em}
    header .heading-row{padding:1.05rem 0 .9rem;border-bottom:1px solid #202729;align-items:center}
    header h1{font-family:Georgia,serif;font-size:clamp(1.9rem,3vw,2.55rem);font-weight:600;letter-spacing:-.03em}
    header .heading-row .eyebrow{display:none}header p{font-size:.78rem;color:#49545a}
    header .header-link{font-size:.75rem;font-weight:500}header .pill{background:none;border:0;border-radius:0;padding:0;color:#175b59;font-size:.85rem}
    .wrap{max-width:1200px;margin:0 auto;padding:.3rem 1.25rem 3rem}.summary-strip{border:0;border-bottom:1px solid #333;border-radius:0;margin:0 0 1.45rem;background:white}
    .summary-strip>div{padding:.65rem 1rem .65rem 0;border:0}.summary-strip span{font-size:.68rem;color:#414c50;letter-spacing:0;text-transform:none}.summary-strip strong{font-size:1.08rem;font-weight:600;margin-top:.1rem}
    .report-layout{grid-template-columns:190px minmax(0,1fr);gap:2rem}.report-nav{font-size:.78rem;line-height:1.25;border-top:2px solid #242b2d;padding:0;top:1rem}.report-nav strong{font-size:.72rem;letter-spacing:0;margin:0;padding:.65rem 0;border-bottom:1px solid var(--line);text-transform:none}.report-nav a{padding:.55rem 0;border-bottom:1px solid #e1e4e3;color:#26383a}
    .panel{border:0;border-top:1px solid #272e30;border-radius:0;padding:1rem 0 1.5rem;margin:0;background:#fff;box-shadow:none}.panel h2{font-family:Georgia,serif;font-size:1.55rem;line-height:1.25;font-weight:500;margin:.15rem 0 .9rem}.panel h3{font-size:1.02rem;margin:1rem 0 .45rem}.panel h4{font-size:.9rem}.panel article+article,.outlook-block+.outlook-block{border-top:1px solid var(--line)}
    .section-kicker{font-size:.68rem;letter-spacing:.04em;color:#2b6862}.muted,small{font-size:.79rem;color:#58666a}.analyst-view{border-top:2px solid #222}.analyst-view h2{font-size:1.8rem}.analyst-view article p:not(.muted){font-size:1.02rem;line-height:1.7;max-width:70ch}.analyst-view article h3{font-size:.75rem;text-transform:uppercase;letter-spacing:.05em;color:var(--accent)}
    .scqr{gap:0;border-top:1px solid #222;margin:0 0 1rem}.scqr article{border:0;border-bottom:1px solid var(--line);border-radius:0;box-shadow:none;padding:.9rem 1rem .9rem 0}.scqr article:nth-child(even){padding-left:1rem}.scqr h2{font-size:.7rem;color:#285e5c}.scqr p{font-size:.87rem;line-height:1.5}
    .chart-card,.metrics-grid>div{border-radius:0;box-shadow:none}.chart-card{border:0;border-top:1px solid var(--line);padding:.6rem 0}.metrics-grid>div{background:#f3f5f4}.data-issues{border-left:0}.locked-rec{border-radius:0}
    .bar-prior{fill:#a5b7b3}.bar-current{fill:#196962}.bar:focus{stroke:#0e3130;stroke-width:3}.bar-label,.bar-zero{font:12px Arial,sans-serif;fill:#4c5c5d}.chart-insight{font-size:.9rem;font-weight:650;line-height:1.45}.outlook-summary{border-left:3px solid var(--accent);padding:.15rem 0 .15rem 1rem;margin:1.1rem 0 1.4rem}.outlook-summary h3{margin:.1rem 0 .4rem}.outlook-summary p:last-child{margin-bottom:0}
    @media(max-width:780px){header .heading-row{gap:.3rem;padding:.8rem 0}.report-layout{grid-template-columns:1fr;gap:.5rem}.report-nav{border-top:0;border-bottom:1px solid var(--line);display:flex;gap:1rem}.report-nav a{border:0}.summary-strip>div{flex:1 1 50%;border-bottom:1px solid #e5e9e8}.panel{padding:1rem 0}.scqr article:nth-child(even){padding-left:0}}
    /* Digital research report: dark masthead, cool paper and precise teal accents. */
    :root{--ink:#14283b;--muted:#5a6e7e;--line:#dbe5ed;--accent:#007f80;--paper:#fff;--bg:#edf3f7;--gold:#f3aa56}
    body{background:radial-gradient(ellipse at 85% 5%,#dceff0 0,transparent 30%),var(--bg);font-family:system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink)}
    a{color:#08787d}a:hover{color:#075153}header{max-width:none;padding:0 max(1.25rem,calc((100vw - 1160px)/2));background:linear-gradient(112deg,#0b2034 0%,#10364a 58%,#115659 125%);border:0;color:#fff;position:relative;overflow:hidden}
    header:after{content:'';position:absolute;right:3%;top:-160px;width:380px;height:380px;border:1px solid #a5f5e71c;border-radius:50%;box-shadow:0 0 0 55px #a5f5e708,0 0 0 110px #a5f5e706;pointer-events:none}
    header .masthead{border-color:#b8e7e735;padding:1rem 0;position:relative;z-index:1}header .brand{color:#d9f5f1;font-size:.69rem;letter-spacing:.16em}header .eyebrow{color:#9ed6d0;letter-spacing:.1em}header .heading-row{position:relative;z-index:1;border:0;padding:1.8rem 0 2.2rem;align-items:center}
    header h1{font-family:system-ui,-apple-system,Segoe UI,sans-serif;font-weight:700;font-size:clamp(2rem,4vw,3rem);letter-spacing:-.045em;color:white}header p{color:#bed2dc;font-size:.84rem}header a,header a:hover{color:#a6e8df}header .pill{padding:.55rem .9rem;border:1px solid #84d9cb77;border-radius:6px;background:#35c9b51c;color:#c8fff5;font-size:.8rem}
    .wrap{max-width:1200px;padding:0 1.25rem 3rem}.summary-strip{position:relative;z-index:2;margin:-1rem 0 1.8rem;border:1px solid #d8e6eb;border-radius:8px;background:#fff;box-shadow:0 10px 28px #0e354814}.summary-strip>div{padding:1rem 1.2rem;border-right:1px solid #e6eef1}.summary-strip>div:last-child{border-right:0}.summary-strip span{font-size:.67rem;color:#667b88;letter-spacing:.08em;text-transform:uppercase}.summary-strip strong{color:#123047;font-size:1.13rem}
    .report-layout{grid-template-columns:190px minmax(0,1fr);gap:2rem}.report-nav{border:0;border-left:2px solid #cbdeda;padding:0 0 0 1rem}.report-nav strong{color:#54717a;font-size:.68rem;letter-spacing:.1em;text-transform:uppercase;border:0;padding:.2rem 0 .7rem}.report-nav a{color:#45616c;border:0;padding:.46rem .45rem;border-radius:5px}.report-nav a:hover{background:#dbece9;color:#0c635e;text-decoration:none}
    .panel{border:1px solid var(--line);border-radius:8px;background:#fff;box-shadow:0 5px 22px #183c4c08;padding:1.35rem 1.5rem;margin:0 0 1rem}.panel h2{font-family:system-ui,-apple-system,Segoe UI,sans-serif;font-size:1.35rem;font-weight:700;letter-spacing:-.025em;color:#163348}.panel h3{color:#183d4c}.section-kicker{font-size:.66rem;letter-spacing:.13em;color:#008579}
    .analyst-view{border-top:3px solid #12a996;background:linear-gradient(135deg,#fff 62%,#f0faf8)}.analyst-view h2{font-size:1.55rem}.analyst-view article h3{color:#087b74}.analyst-view article p:not(.muted){font-size:1rem;line-height:1.72}
    .scqr{gap:.7rem;border:0;margin:0 0 1rem}.scqr article,.scqr article:nth-child(even){border:1px solid var(--line);border-top:3px solid #98d9cc;border-radius:7px;background:#fff;padding:1rem 1.15rem;box-shadow:0 3px 14px #183c4c08}.scqr h2{color:#087b74}.outlook-summary{background:#eef9f6;border:1px solid #cdeae2;border-left:3px solid #0eaa95;border-radius:5px;padding:.85rem 1rem;margin:1rem 0 1.4rem}.outlook-block+.outlook-block,.panel article+article{border-color:#e2eaed}
    .chart-card{border:1px solid #dce9ed;border-radius:7px;padding:.9rem;background:linear-gradient(145deg,#fbfefe,#f6fafb)}.chart-card h3{margin:.1rem 0 .5rem}.chart-insight{color:#1c5154}.bar-prior{fill:#9fb9c4}.bar-current{fill:#079b8b}.bar-label,.bar-zero{fill:#536e78}.chart-card th,.chart-card td{border-color:#dfebed}.chart-card th{color:#526974}.charts{align-items:start}
    .metrics-grid>div{border:1px solid #d8e8e9;border-radius:6px;background:#f2f9f8}.locked-rec{background:#eaf7f3;border-color:#0b9c88}.slider-row input{accent-color:#078e82}.data-issues{border-left:3px solid #d7a05c;background:#fffcf6}.footer{color:#647987}.source-list a{overflow-wrap:anywhere}
    .financial-analysis{border-top:3px solid #12a996}.financial-analysis h4{color:#174953}.financial-table,.recommendation-detail{overflow-x:auto}.financial-table table,.recommendation-detail table{border-collapse:collapse;width:100%;font-size:.82rem}.financial-table table{min-width:680px}.financial-table th,.financial-table td,.recommendation-detail th,.recommendation-detail td{padding:.65rem;border-bottom:1px solid #dbe5ed;text-align:left;vertical-align:top;overflow-wrap:anywhere}.financial-table th:nth-child(2),.financial-table td:nth-child(2){white-space:nowrap}
    .opening-summary{position:relative;margin-top:-.75rem;border-top:3px solid #12a996}.opening-summary p{margin:0 0 .5rem;max-width:90ch}.opening-summary p:has(a){margin:.8rem 0 0}.opening-summary a[href^="#"]{display:inline-block;padding:.55rem .85rem;border-radius:5px;background:#12685f;color:white;font-weight:700;text-decoration:none}.opening-summary a[href^="#"]:hover{background:#0a514b}.opening-summary+.summary-strip{margin-top:0}.recommendation-detail table{min-width:540px}
    .evidence-group{overflow-wrap:anywhere}#analyst,#financials{scroll-margin-top:1rem}#analyst:focus-visible,#financials:focus-visible{outline:3px solid #08787d;outline-offset:4px}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
    @media(max-width:780px){header .masthead{gap:1rem}header .heading-row{padding:1.1rem 0 1.8rem}.wrap{padding:0 1rem 2rem}.summary-strip{margin-top:-.8rem}.summary-strip>div{padding:.8rem 1rem;border-right:1px solid #e6eef1}.report-layout{grid-template-columns:1fr;gap:.5rem}.report-nav{position:static;border:0;border-bottom:1px solid #d9e8e8;padding:0 0 .35rem;display:flex;overflow:auto;white-space:nowrap}.report-nav a{flex:none}.panel{padding:1.15rem}.scqr article,.scqr article:nth-child(even){padding:.9rem 1rem}.charts,.scqr,.scenario-controls{grid-template-columns:1fr}}
    .report-layout{grid-template-columns:220px minmax(0,1fr)}
    .report-nav{padding:0 0 0 .85rem}
    .report-nav details{border:0;margin:0;padding:0}
    .report-nav summary{padding:.45rem .5rem;color:#163348;font-size:.95rem}
    .report-nav .contents-list{max-height:calc(100dvh - 5rem);overflow:auto;padding:.2rem .35rem .4rem}
    .report-nav p{color:#45616c;font-weight:700;font-size:.73rem;margin:.65rem 0 .2rem}
    .report-nav ul{list-style:none;margin:0;padding:0}
    .report-nav a{padding:.42rem .5rem}
    .report-nav a[aria-current="location"]{background:#dbece9;color:#104d49;font-weight:700}
    .header-links{display:flex;flex-wrap:wrap;gap:.25rem 1rem}
    .opening-summary:focus-visible,.report-main [tabindex="-1"]:focus-visible{outline:3px solid #08787d;outline-offset:3px}
    .report-main [tabindex="-1"],.opening-summary{scroll-margin-top:1rem}
    @media(max-width:780px){
        html{scroll-padding-top:3.85rem}
        .report-layout{grid-template-columns:minmax(0,1fr)}
        .report-nav{display:block;position:sticky;top:0;z-index:5;overflow:visible;white-space:normal;padding:0;border:1px solid var(--line);border-radius:8px;background:#fff;box-shadow:0 3px 12px #173c4c16}
        .report-nav summary{padding:.85rem 1rem}
        .report-nav .contents-list{max-height:50dvh;padding:0 .75rem .75rem}
        .report-nav a{padding:.6rem .5rem}
    }
    @media print{body{background:white}.report-nav{display:none}.report-layout{display:block}.panel,.scqr article{box-shadow:none;break-inside:avoid}header{padding:1rem 0}.wrap{padding:1rem 0}.panel{margin-bottom:.6rem}}
    '''

def _report_contents(content: str) -> str:
    """List available jump targets in reading order."""
    groups = (
        ('Decision and outlook', (
            ('at-a-glance', 'At a glance'),
            ('investment-recommendation', 'Full investment recommendation'),
            ('credit-assessment', 'Credit analyst’s assessment'),
            ('overview', 'Report context'),
            ('outlook', 'Outlook and company developments'),
        )),
        ('Financial evidence', (
            ('agency-rating', 'Dated agency rating'),
            ('financial-analysis', 'Financial interpretation'),
            ('price-title', 'Share price scenario'),
            ('credit-title', 'Credit stress scenarios'),
            ('charts-title', 'Financial charts and results'),
            ('five-year-title', 'Five-year history'),
            ('key-evidence', 'Key findings'),
            ('report-risks', 'Risks and evidence gaps'),
            ('worksheet-calculations', 'Worksheet calculations'),
            ('credit-calculations', 'Credit calculations and flags'),
        )),
        ('Sources and checks', (
            ('report-sources', 'Source links'),
            ('data-issues-title', 'Missing data and calculations'),
            ('source-check-title', 'Source checks'),
        )),
    )
    available = set(re.findall(r'<[a-z][^>]*?\sid="([^"]+)"', content))
    items = []
    for label, entries in groups:
        links = ''.join(f'<li><a href="#{target}">{html.escape(title)}</a></li>'
                        for target, title in entries if target in available)
        if links:
            items.append(f'<p>{html.escape(label)}</p><ul>{links}</ul>')
    return ('<nav class="report-nav" aria-label="Report contents"><details open>'
            '<summary id="report-contents">In this report</summary><div class="contents-list">' + ''.join(items)
            + '</div></details></nav>')


CONTENTS_SCRIPT = r'''(() => {
    const nav = document.querySelector('.report-nav');
    const menu = nav.querySelector('details');
    const summary = menu.querySelector('summary');
    const narrow = matchMedia('(max-width:780px)');
    const syncMenu = () => { menu.open = !narrow.matches; };
    const syncLocation = () => {
        for (const link of nav.querySelectorAll('a')) {
            if (link.hash === location.hash) link.setAttribute('aria-current', 'location');
            else link.removeAttribute('aria-current');
        }
        const destination = document.getElementById(location.hash.slice(1));
        if (destination === summary) menu.open = true;
        if (destination instanceof HTMLDetailsElement) destination.open = true;
    };
    syncMenu();
    syncLocation();
    narrow.addEventListener('change', syncMenu);
    window.addEventListener('hashchange', syncLocation);
    document.querySelector('.header-links a[href="#report-contents"]').addEventListener('click', () => { menu.open = true; });
    nav.addEventListener('click', event => {
        const link = event.target.closest('a');
        if (!link) return;
        if (narrow.matches) menu.open = false;
        const destination = document.getElementById(link.hash.slice(1));
        if (destination instanceof HTMLDetailsElement) destination.open = true;
    });
})();'''

def _brief_html(report: 'str', report_path: 'Path', kind: 'str', directories: 'list[Path]') -> 'str':
    original_report = report
    report = OPENING_BLOCK.sub('', report)
    issues: list[str] = []
    source_checks = []
    if kind in {'credit', 'one-desk'}:
        report, source_checks = _prepare_credit_source_checks(report)
    facts, _ = _find_json(directories, 'facts.json', lambda row: 'concepts' in row)
    credit_facts, credit_dir = _find_json(directories, 'facts.json', lambda row: 'metrics_by_filing' in row)
    credit_calculations = _load_json(credit_dir, 'calculations.json') if credit_dir else None
    credit_flags = _load_json(credit_dir, 'financial_flags.json') if credit_dir else None
    worksheet = _worksheet_text(report, directories) or ''
    price_data = _price_inputs(worksheet, _worksheet_rules()) if kind in {'equity', 'one-desk'} else None
    stress_data = _credit_scenario(credit_facts, credit_calculations, credit_flags) if kind in {'credit', 'one-desk'} else None
    if kind in {'equity', 'one-desk'} and not price_data:
        _add_data_issue(issues, 'Share price scenario', 'the saved worksheet did not include both a dated market price and a low-case value per share.')
    if kind in {'credit', 'one-desk'} and (
        not stress_data
        or (_decimal(stress_data.get('cash_usd')) is None and _decimal(stress_data.get('defined_debt_usd')) is None)
    ):
        stress_data = None
        _add_data_issue(issues, 'Credit stress scenario', 'the saved report did not contain a usable cash or defined-debt baseline.')

    company_data = facts or credit_facts
    company = (company_data or {}).get('company') or {}
    title_match = re.search(r'(?im)^#\s+(?:Credit Challenge Desk:\s*)?(.+?)\s+\(([A-Z0-9][A-Z0-9.\-]{0,14})\)\s*$', report)
    company_name = str(company.get('name') or (title_match.group(1) if title_match else '')).strip()
    ticker = str(company.get('ticker') or (title_match.group(2) if title_match else '')).strip()
    date_match = re.search(r'(?im)^\*\*Analysis date:\*\*\s*(\d{4}-\d{2}-\d{2})\s*$|^Analysis date:\s*(\d{4}-\d{2}-\d{2})\s*$', report)
    analysis_date = (date_match.group(1) or date_match.group(2)) if date_match else ''
    if not company_name:
        _add_data_issue(issues, 'Company name', 'the saved report and filing facts did not identify it.')
    if not ticker:
        _add_data_issue(issues, 'Ticker', 'the saved report and filing facts did not identify it.')
    if not analysis_date:
        _add_data_issue(issues, 'Analysis date', 'the saved report did not provide one.')

    recommendation, thesis = _recommendation(report) if kind != 'credit' else ('Unavailable in this report', '')
    has_recommendation = recommendation != 'Unavailable in this report'
    if kind in {'equity', 'one-desk'} and not has_recommendation:
        _add_data_issue(issues, 'Saved equity recommendation', 'the report did not contain a Buy, Hold, or Sell conclusion.')
    resolution = _resolution(report, kind, recommendation, thesis)
    bottom_line = credit_assessment_text(original_report, credit_calculations, credit_flags) if kind == 'credit' else ''
    if bottom_line:
        resolution = bottom_line
    question = _question(report, worksheet, kind, recommendation)
    risks, evidence = _risks(report), _evidence(report)
    charts = _equity_charts(facts) + _credit_charts(credit_facts, credit_calculations)
    sources = _source_links(report)

    situation_parts = []
    if company_name and ticker:
        situation_parts.append(f'{company_name} ({ticker})')
    elif company_name or ticker:
        situation_parts.append(company_name or ticker)
    if analysis_date:
        situation_parts.append(f'analysis date {analysis_date}')
    situation_parts.append(
        'the brief shows the recommendation saved in the report'
        if has_recommendation
        else f'this brief summarizes the saved {kind.replace("-", " ")} report'
    )
    situation = '; '.join(situation_parts)
    complication = risks[0] if risks else ''
    if not complication:
        _add_data_issue(issues, 'Complication summary', 'the saved report did not provide an extractable risk statement.')
    if not resolution:
        _add_data_issue(issues, 'Resolution summary', 'the saved report did not provide an extractable conclusion.')

    evidence_groups = {}
    for heading, body in evidence:
        evidence_groups.setdefault(heading or 'Saved evidence', []).append(body)
    evidence_html = ''.join(
        '<section class="evidence-group"><h3>' + html.escape(heading) + '</h3><ul>'
        + ''.join('<li>' + _render_markdown(body) + '</li>' for body in entries)
        + '</ul></section>'
        for heading, entries in evidence_groups.items()
    )
    if not evidence_html:
        _add_data_issue(issues, 'Key evidence section', 'the saved report did not contain extractable source-backed evidence.')
    risk_html = (
        '<section class="panel"><h2 id="report-risks" tabindex="-1">Risks and evidence gaps</h2><ul>'
        + ''.join('<li>' + html.escape(item) + '</li>' for item in risks)
        + '</ul></section>'
        if risks else ''
    )
    if not risks:
        _add_data_issue(issues, 'Risks and evidence gaps', 'the saved report did not contain extractable risk statements.')
    source_items = ''.join(
        '<li><a href="' + html.escape(url, quote=True) + '" target="_blank" rel="noopener noreferrer">'
        + html.escape(label) + '</a></li>'
        for label, url in sources
    )
    source_html = (
        '<section class="panel"><h2 id="report-sources" tabindex="-1">Source links</h2><ul class="source-list">' + source_items + '</ul></section>'
        if source_items else ''
    )
    if not source_items:
        _add_data_issue(issues, 'Source links', 'the saved report did not include a usable source URL.')

    calculation_details = []
    if worksheet:
        calculation_text = _section_text(
            _sections(worksheet),
            'Owner cash flow and value range|Debt and parent|Liquidity|Live release view|Not known',
        )
        if calculation_text:
            calculation_details.append(
                '<details id="worksheet-calculations" tabindex="-1"><summary>Worksheet calculations and inputs</summary>'
                + _render_markdown(calculation_text[:18000]) + '</details>'
            )
    if kind in {'credit', 'one-desk'}:
        credit_text = _section_text(_sections(report), 'What the filings show|Financial flags|Credit interpretation')
        if credit_text:
            calculation_details.append(
                '<details id="credit-calculations" tabindex="-1"><summary>Credit calculations and reported flags</summary>'
                + _render_markdown(credit_text[:18000]) + '</details>'
            )
    calc_html = (
        '<section class="panel"><h2>Calculation details</h2>' + ''.join(calculation_details) + '</section>'
        if calculation_details else ''
    )
    if not calculation_details:
        _add_data_issue(issues, 'Calculation details', 'the saved report did not contain a recognized calculation section.')
    if not charts:
        _add_data_issue(issues, 'Comparable dated value charts', 'two comparable periods with dates and SEC source links were not available.')

    type_label = {'equity': 'Equity report', 'credit': 'Credit report', 'one-desk': 'One Desk report'}.get(kind, 'Investor report')
    appendix = quote(report_path.name, safe='._-')
    script_data = _json_for_script({'priceScenario': price_data, 'creditScenario': stress_data})
    css = _brief_css() + '''
    .chat-launch{position:fixed;right:24px;bottom:24px;z-index:20;border:0;border-radius:30px;background:#12685f;color:white;font:600 15px system-ui;padding:14px 20px;box-shadow:0 8px 30px #092e3260;cursor:pointer}
    .chat-panel{position:fixed;z-index:21;right:24px;bottom:85px;width:min(390px,calc(100vw - 32px));height:min(560px,calc(100vh - 115px));background:white;border:1px solid #cbdedb;border-radius:14px;box-shadow:0 15px 50px #17333340;display:flex;flex-direction:column;overflow:hidden}
    .chat-panel[hidden]{display:none}.chat-header{background:#123c40;color:white;padding:14px 16px;display:flex;justify-content:space-between;align-items:center}.chat-header strong{font-size:16px}.chat-header button{border:0;background:transparent;color:white;font-size:23px;cursor:pointer}.chat-messages{flex:1;overflow:auto;padding:14px;display:flex;flex-direction:column;gap:10px}.chat-message{max-width:94%;padding:10px 12px;border-radius:10px;background:#eff5f3;white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px;line-height:1.45}.chat-message.user{align-self:flex-end;background:#dbefea}.chat-message a{display:block;margin-top:6px;font-size:12px}.chat-form{padding:12px;border-top:1px solid #dae5e2;display:flex;gap:8px}.chat-form input{min-width:0;flex:1;border:1px solid #bed2ce;border-radius:8px;padding:10px;font:inherit}.chat-form button{border:0;border-radius:8px;background:#12685f;color:white;padding:0 14px;cursor:pointer}.chat-form button:disabled{opacity:.55}.chat-caption{font-size:12px;color:#617a77;padding:0 14px 8px;margin:0}.chat-error{color:#9a3e35;font-size:13px;padding:0 14px}.chat-panel a{color:#176a60}@media print{.chat-panel,.chat-launch{display:none}}
    ''' + MORE_BELOW_CSS
    js = r"""(() => {
const data=JSON.parse(document.getElementById('brief-data').textContent);
const fmtUsd=value=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2}).format(value);
const fmtPct=value=>Number.isFinite(value)?value.toFixed(2)+'%':'';
const fmtMillions=value=>Number.isFinite(value)?(value/1000000).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})+' million':'';
const setText=(id,value)=>{const node=document.getElementById(id);if(node)node.textContent=value;};
const renderPrice=()=>{const s=data.priceScenario,slider=document.getElementById('share-price');if(!s||!slider)return;const price=Number(slider.value),low=Number(s.low_case_value_per_share_usd);setText('share-price-output',fmtUsd(price));const valid=Number.isFinite(price)&&price>0&&Number.isFinite(low),margin=valid?(low-price)/price*100:NaN,view=valid?(margin>0?'more than price':'less than price'):'',pricePass=valid?price<=Number(s.safety_price_multiple)*low:null,states=[pricePass,s.liquidity_supported,s.no_material_unknowns],conviction=states.includes(false)?'low':states.every(value=>value===true)?'high':'';setText('mos-output',fmtPct(margin));setText('view-output',view);setText('conviction-output',conviction);};
const renderCredit=()=>{const s=data.creditScenario;if(!s)return;const cashSlider=document.getElementById('cash-decline'),debtSlider=document.getElementById('debt-increase'),cashPct=cashSlider?Number(cashSlider.value):0,debtPct=debtSlider?Number(debtSlider.value):0,cash=s.cash_usd===null?NaN:Number(s.cash_usd)*(1-cashPct/100),debt=s.defined_debt_usd===null?NaN:Number(s.defined_debt_usd)*(1+debtPct/100);setText('cash-decline-output',cashPct+'%');setText('debt-increase-output',debtPct+'%');setText('stressed-cash',fmtMillions(cash));setText('stressed-debt',fmtMillions(debt));setText('stressed-net-debt',Number.isFinite(cash)&&Number.isFinite(debt)?fmtMillions(debt-cash):'');const priorCash=s.prior_cash_usd===null?NaN:Number(s.prior_cash_usd),priorDebt=s.prior_defined_debt_usd===null?NaN:Number(s.prior_defined_debt_usd);if(s.cash_flag_available&&Number.isFinite(cash)&&Number.isFinite(priorCash))setText('cash-flag',cash<priorCash?'triggered: stressed cash is below the prior reported balance':'no flag: stressed cash is not below the prior reported balance');if(s.debt_flag_available&&Number.isFinite(debt)&&Number.isFinite(priorDebt))setText('debt-flag',debt>priorDebt?'triggered: stressed defined debt is above the prior reported balance':'no flag: stressed defined debt is not above the prior reported balance');};
['share-price','cash-decline','debt-increase'].forEach(id=>{const node=document.getElementById(id);if(node)node.addEventListener('input',id==='share-price'?renderPrice:renderCredit);});renderPrice();renderCredit();
})();"""
    identity = (company_name + (f' ({ticker})' if ticker else '')) if company_name else ticker
    h1 = identity or type_label
    date_html = '<p>Analysis date: ' + html.escape(analysis_date) + '</p>' if analysis_date else ''
    header = (
        '<header><div class="masthead"><span class="brand">Research Desk <span aria-hidden="true"> / </span> AI Insights</span>'
        '<span class="eyebrow">' + html.escape(type_label) + '</span></div>'
        '<div class="heading-row"><div><div class="eyebrow">Company research</div><h1>' + html.escape(h1) + '</h1>'
        + date_html + '<div class="header-links"><a class="header-link" href="' + appendix
        + '" target="_blank" rel="noopener noreferrer">Read the full research report ↗</a>'
        + '<a class="header-link" href="#report-contents">Browse contents</a></div></div></div></header>'
    )
    strip = []
    if analysis_date:
        strip.append('<div><span>Analysis date</span><strong>' + html.escape(analysis_date) + '</strong></div>')
    if price_data:
        strip.append('<div><span>Saved share price · ' + html.escape(price_data['price_date']) + '</span><strong>'
                     + html.escape(_money(price_data['baseline_price_usd'])) + '</strong></div>')
        if not price_data.get('judgment_conflict'):
            strip.append('<div><span>Worksheet low-case estimate / share</span><strong>'
                         + html.escape(_money(price_data['low_case_value_per_share_usd'])) + '</strong>'
                         + ('<span>Uses a historical share-count proxy</span>' if price_data.get('share_proxy') else '') + '</div>')
        else:
            _add_data_issue(issues, 'Worksheet valuation', 'the saved judgment conflicts with the calculated estimate. Review the worksheet before relying on it.')
    strip_html = '<div class="summary-strip">' + ''.join(strip) + '</div>' if strip else ''
    agency_html = ''
    if kind == 'credit' and credit_dir:
        rating = _load_json(credit_dir, 'agency_ratings.json') or {}
        if rating.get('status') != 'unavailable' and all(rating.get(k) for k in ('agency', 'rating', 'rating_date')):
            description = f"{rating['agency']}: {rating['rating']} as of {rating['rating_date']}"
            if rating.get('outlook'):
                description += f"; outlook {rating['outlook']}"
            agency_html = '<section class="panel"><h3 id="agency-rating" tabindex="-1">Dated agency rating</h3><p>' + html.escape(description) + '. Current status is unconfirmed.</p></section>'
    cards = []
    for label, content in (('Company and report', situation), ('Main concern', complication), ('Question', question)):
        if content:
            cards.append('<article><h2>' + label + '</h2><p>' + html.escape(content) + '</p></article>')
    scqr_html = '<section class="scqr" aria-label="Situation, Complication, Question, Resolution">' + ''.join(cards) + '</section>' if cards else ''
    analyst_html = _analyst_views(report, kind, issues)
    target = 'analyst' if analyst_html and (kind == 'credit' or recommendation_section(report)) else 'financials'
    opening = report_opening(report, kind, target=target, credit_assessment=bottom_line)
    glance_start = '<section class="panel opening-summary" id="at-a-glance" tabindex="-1" aria-label="At a glance">' + _render_markdown(opening)
    outlook_html = _analyst_outlook(report)
    scenario_html = ''
    if kind in {'equity', 'one-desk'} and price_data and not price_data.get('judgment_conflict'):
        scenario_html += _price_section(price_data, recommendation, issues)
    if kind in {'credit', 'one-desk'} and stress_data:
        scenario_html += _credit_section(stress_data, issues)
    charts_html = _chart_cards(charts) + _five_year_section(directories)
    financial_analysis_html = (_financial_analyst_analysis(report, kind, issues, include_equity=False)
                               if kind == 'credit' or credit_facts else '')
    evidence_section = '<section class="panel"><h2 id="key-evidence" tabindex="-1">Key evidence</h2>' + evidence_html + '</section>' if evidence_html else ''
    model_match = re.search(r'(?im)^(?:\*\*Model:\*\*|Model:)[ \t]*(\S.*?)[ \t]*$', report)
    model_note = (' Model: ' + html.escape(model_match.group(1)) + '.') if model_match else ''
    footer = '<p class="footer">This brief summarizes the saved report. Read the Markdown appendix for verification tables, source logs, and unresolved evidence.' + model_note + '</p>'
    main_sections = (
        analyst_html
        + '<section id="overview" tabindex="-1" aria-labelledby="scqr-title"><div class="panel"><h2 id="scqr-title">Report context</h2></div>' + scqr_html + '</section>'
        + outlook_html
        + '<section id="financials" tabindex="-1" aria-labelledby="financial-evidence-title"><div class="panel"><div class="section-kicker">SUPPORTING DETAIL</div><h2 id="financial-evidence-title">Financial evidence</h2></div>'
        + agency_html + financial_analysis_html + scenario_html + charts_html + evidence_section + risk_html + calc_html + source_html + '</section>'
        + _data_issue_appendix(issues) + _source_check_appendix(source_checks)
    )
    available = set(re.findall(r'<[a-z][^>]*?\sid="([^"]+)"', main_sections))
    glance_html = glance_start + more_below_html([(target, label) for target, label in MORE_BELOW_BRIEF
                                                  if target in available]) + '</section>'
    nav = _report_contents(glance_html + main_sections)
    chat = '''<button class="chat-launch" id="chat-open" type="button" aria-controls="report-chat" aria-expanded="false">Ask about this report</button>
    <aside class="chat-panel" id="report-chat" hidden aria-label="Report chat"><div class="chat-header"><strong>Ask about this report</strong><button id="chat-close" type="button" aria-label="Close chat">×</button></div>
    <div class="chat-messages" id="chat-messages" role="log" aria-live="polite"><div class="chat-message">Ask me to explain the recommendation, evidence, risks, or a calculation in this saved report.</div></div>
    <p class="chat-error" id="chat-error" role="status"></p><form class="chat-form" id="chat-form"><input id="chat-question" aria-label="Your question" placeholder="Ask a question…" maxlength="1200" required><button type="submit">Send</button></form><p class="chat-caption">Answers use the saved report. Check cited sections for context.</p></aside>'''
    chat_js = r'''(()=>{const open=document.getElementById('chat-open'),panel=document.getElementById('report-chat'),close=document.getElementById('chat-close'),form=document.getElementById('chat-form'),input=document.getElementById('chat-question'),messages=document.getElementById('chat-messages'),error=document.getElementById('chat-error'),send=form.querySelector('button');let history=[];
    open.addEventListener('click',()=>{panel.hidden=false;open.setAttribute('aria-expanded','true');input.focus()});close.addEventListener('click',()=>{panel.hidden=true;open.setAttribute('aria-expanded','false');open.focus()});
    function add(text,role){const item=document.createElement('div');item.className='chat-message '+role;item.textContent=text;messages.appendChild(item);messages.scrollTop=messages.scrollHeight;return item}
    form.addEventListener('submit',async e=>{e.preventDefault();const question=input.value.trim();if(!question)return;error.textContent='';if(!location.pathname.startsWith('/api/run-files/')){error.textContent='Open this report from the running One Desk web app to use chat.';return}const reportUrl=new URL(document.querySelector('.header-link').getAttribute('href'),location.href);if(reportUrl.origin!==location.origin||!reportUrl.pathname.startsWith('/api/run-files/')){error.textContent='This report could not be found. Open it from the One Desk web app.';return}let report;try{report=decodeURIComponent(reportUrl.pathname.slice('/api/run-files/'.length))}catch{error.textContent='This report address could not be read.';return}add(question,'user');input.value='';send.disabled=true;send.textContent='Thinking…';try{const response=await fetch('/api/report-chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({report,question,history:history.slice(-8)})});const data=await response.json();if(!response.ok)throw new Error(data.error||'Chat is unavailable. Please try again.');const item=add(data.answer,'assistant');if(data.sources&&data.sources.length){for(const source of data.sources){const link=document.createElement('a');link.href=reportUrl.href;link.target='_blank';link.rel='noopener noreferrer';link.textContent=source.id+' · '+source.heading+' — open report';item.appendChild(link)}}else{const note=document.createElement('small');note.textContent=' No report section was cited; check the report before relying on this answer.';item.appendChild(note)}history.push({role:'user',content:question},{role:'assistant',content:data.answer.slice(0,3000)})}catch(err){error.textContent=err.message||'Chat is unavailable. Please try again.'}finally{send.disabled=false;send.textContent='Send';input.focus()}})})();'''
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'unsafe-inline\'; img-src \'none\'; connect-src \'self\'; object-src \'none\'; base-uri \'none\'">'
        '<title>' + html.escape(h1 + ' investor brief') + '</title><style>' + css + '</style></head><body>'
        + header + '<main class="wrap">' + glance_html + strip_html + '<div class="report-layout">' + nav
        + '<div class="report-main">' + main_sections + footer + '</div></div>'
        + '</main>' + chat + '<script id="brief-data" type="application/json">' + script_data
        + '</script><script>' + js + '</script><script>' + CONTENTS_SCRIPT + '</script><script>' + chat_js + '</script></body></html>\n'
    )

def generate_investor_brief(report_path: 'str | Path', *, kind: 'str', data_dirs: 'list[str | Path] | None'=None, html_path: 'str | Path | None'=None) -> 'Path':
    '''Write a self-contained brief and add its new-tab link to the Markdown report.'''

    report_path = Path(report_path).resolve()
    report = report_path.read_text(encoding='utf-8')
    clean_report = strip_leading_brief_link(report)
    directories = _unique_dirs([report_path.parent, *(data_dirs or [])])
    output = Path(html_path).resolve() if html_path else report_path.with_name(BRIEF_NAME)
    output.write_text(_brief_html(clean_report, report_path, kind, directories), encoding='utf-8', newline='\n')
    linked = _brief_anchor(clean_report)
    if linked != report:
        report_path.write_text(linked, encoding='utf-8', newline='\n')
    return output

# WARNING: Decompyle incomplete
