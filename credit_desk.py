"""Build a preliminary, source-preserving issuer credit screen from SEC filings."""
import argparse
import json
import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from urllib.parse import quote_plus, urlencode

import bond_risk as bond
from equity_desk.credit_screen import select_filing_fact
from equity_desk.agency_evidence import discover, discover_exa, read_record, validate
from equity_desk.financial_flags import calculate_flags, render_financial_flags
from equity_research_data_desk import SecClient, text_from_html

ROOT = Path(__file__).resolve().parent


def append_perspectives(folder, original_report):
    """Place the saved perspectives after the original report, preserving both files."""
    perspective_text = (folder / 'credit_perspectives.md').read_text(encoding='utf-8')
    (folder / 'credit_report.md').write_text(original_report.rstrip() + '\n\n---\n\n' + perspective_text, encoding='utf-8')


def submissions(client, cik):
    url = f"https://data.sec.gov/submissions/CIK{cik:010d}.json"
    root = client.json(url)
    blocks = [root.get('filings', {}).get('recent', {})]
    for item in root.get('filings', {}).get('files', []):
        blocks.append(client.json('https://data.sec.gov/submissions/' + item['name']))
    rows = []
    for block in blocks:
        for i, form in enumerate(block.get('form', [])):
            if form in ('10-K', '10-Q', '8-K'):
                rows.append({key: block.get(key, [None] * len(block['form']))[i] for key in
                             ('form', 'filingDate', 'reportDate', 'accessionNumber', 'primaryDocument')})
    return rows, url


def extract_metrics(raw, filings):
    result = {}
    annual = next((f for f in filings if f['form'] == '10-K' and f.get('period_end')), None)
    for filing in filings:
        form = filing['form']
        if form not in ('10-K', '10-Q'):
            continue
        duration = 'annual' if form == '10-K' else 'quarter'
        cash_period = 'annual' if form == '10-K' else 'cumulative'
        specs = {'debt_current': ('LongTermDebtCurrent', 'instant'),
                 'debt_noncurrent': ('LongTermDebtNoncurrent', 'instant'),
                 'cash': ('CashAndCashEquivalentsAtCarryingValue', 'instant'),
                 'operating_income': ('OperatingIncomeLoss', duration),
                 'interest_expense': ('InterestExpenseNonoperating', duration),
                 'notes_current': ('NotesPayableCurrent', 'instant'),
                 'notes_noncurrent': ('LongTermNotesAndLoans', 'instant'),
                 'cash_from_operations': ('NetCashProvidedByUsedInOperatingActivities', cash_period),
                 'capex': ('PaymentsToAcquirePropertyPlantAndEquipment', cash_period),
                 'investing_cash_flow': ('NetCashProvidedByUsedInInvestingActivities', cash_period),
                 'financing_cash_flow': ('NetCashProvidedByUsedInFinancingActivities', cash_period),
                 'acquisition_payments': ('PaymentsToAcquireBusinessesNetOfCashAcquired', cash_period),
                 'debt_proceeds': ('ProceedsFromIssuanceOfDebt', cash_period),
                 'debt_repayments': ('RepaymentsOfDebt', cash_period)}
        result[form] = {name: value for name, (tag, period) in specs.items()
                        if (value := select_filing_fact(raw, tag, filing, period)) is not None}
        # These are distinct XBRL concepts: only use an alternative when all
        # eligible facts agree. Do not silently choose among conflicting tags.
        interest = []
        for tag in ('InterestExpenseNonoperating', 'InterestExpenseNonOperating', 'InterestExpense'):
            item = select_filing_fact(raw, tag, filing, duration)
            if item:
                interest.append(item)
            else:
                rows = raw.get('facts', {}).get('us-gaap', {}).get(tag, {}).get('units', {}).get('USD', [])
                if any(r.get('accn', '').replace('-', '') == filing['accession'].replace('-', '')
                       and r.get('form') == form and r.get('end') == filing['period_end'] for r in rows):
                    interest.append(None)
        if interest and all(interest) and len({(x['value'], x['start'], x['end']) for x in interest}) == 1:
            result[form]['interest_expense'] = interest[0]
        else:
            result[form].pop('interest_expense', None)
        if form == '10-Q':
            # The annual filing establishes the fiscal-year boundary. Do not
            # mistake a stand-alone quarter for year-to-date cash flow.
            try:
                end = date.fromisoformat(filing['period_end'])
                year_end = date.fromisoformat(annual['period_end'])
                if year_end >= end:
                    year_end = year_end.replace(year=year_end.year - 1)
                fiscal_start = year_end + timedelta(days=1)
                if not 0 < (end - fiscal_start).days < 330:
                    raise ValueError('fiscal boundary unavailable')
                for name in ('cash_from_operations', 'capex', 'investing_cash_flow', 'financing_cash_flow',
                             'acquisition_payments', 'debt_proceeds', 'debt_repayments'):
                    item = result[form].get(name)
                    if item and abs((date.fromisoformat(item['start']) - fiscal_start).days) > 7:
                        result[form].pop(name)
            except (TypeError, ValueError, KeyError):
                for name in ('cash_from_operations', 'capex', 'investing_cash_flow', 'financing_cash_flow',
                             'acquisition_payments', 'debt_proceeds', 'debt_repayments'):
                    result[form].pop(name, None)
    return result


def calculate_metrics(metrics):
    """Calculate each measure only from compatible, whole-USD inputs."""
    output = {}
    for form, data in metrics.items():
        def compatible(*names):
            items = [data.get(n) for n in names]
            if any(x is None or x.get('unit') != 'USD' for x in items):
                return False
            return len({(x.get('start'), x.get('end'), x.get('accession')) for x in items}) == 1
        def v(name):
            return Decimal(data[name]['value'])
        debt = None
        if compatible('debt_current', 'debt_noncurrent') and v('debt_current') >= 0 and v('debt_noncurrent') >= 0:
            debt = v('debt_current') + v('debt_noncurrent')
        net = debt - v('cash') if debt is not None and compatible('debt_current', 'debt_noncurrent', 'cash') and v('cash') >= 0 else None
        coverage = v('operating_income') / v('interest_expense') if compatible('operating_income', 'interest_expense') and v('interest_expense') > 0 else None
        fcf = v('cash_from_operations') - v('capex') if compatible('cash_from_operations', 'capex') and v('capex') >= 0 else None
        notes = v('notes_current') + v('notes_noncurrent') if compatible('notes_current', 'notes_noncurrent') and v('notes_current') >= 0 and v('notes_noncurrent') >= 0 else None
        net_notes = notes - v('cash') if notes is not None and compatible('notes_current', 'notes_noncurrent', 'cash') and v('cash') >= 0 else None
        output[form] = {k: str(x) if x is not None else None for k, x in {
            'defined_debt_usd': debt, 'net_debt_usd': net,
            'notes_and_loans_usd': notes, 'notes_and_loans_less_cash_usd': net_notes,
            'interest_coverage_x': coverage, 'operating_cash_flow_less_capex_usd': fcf}.items()}
    return output


def build_flags(metrics, as_of, raw=None, filings=None):
    concepts = {}
    mapping = {'cash_from_operations': 'cash_from_operations', 'capex': 'additions_to_property_and_equipment',
               'cash': 'cash_and_cash_equivalents', 'debt_current': 'long_term_debt_current',
               'debt_noncurrent': 'long_term_debt_noncurrent'}
    for key, target in mapping.items():
        x = metrics.get('10-K', {}).get(key)
        if x:
            concepts[target] = {'tag': x['tag'], 'unit': 'USD', 'current': {'val': x['value'],
                'start': x['start'], 'end': x['end'], 'accn': x['accession'], 'filed': x['filed']}}
            if raw and filings and key in ('cash', 'debt_current', 'debt_noncurrent'):
                annual = next((f for f in filings if f['form'] == '10-K'), None)
                tag = x['tag'].split(':', 1)[1]
                rows = raw.get('facts', {}).get('us-gaap', {}).get(tag, {}).get('units', {}).get('USD', [])
                if annual:
                    dates = sorted({r.get('end') for r in rows if r.get('end') and r['end'] < annual['period_end']
                                    and r.get('accn', '').replace('-', '') == annual['accession'].replace('-', '')
                                    and r.get('form') == '10-K' and not r.get('start')}, reverse=True)
                    if dates:
                        prior = select_filing_fact(raw, tag, dict(annual, period_end=dates[0]), 'instant')
                        if prior:
                            concepts[target]['prior'] = {'val': prior['value'], 'end': prior['end'],
                                'accn': prior['accession'], 'filed': prior['filed']}
    result = calculate_flags({'as_of': as_of, 'concepts': concepts}, 'facts.json')
    result['flags'].extend(since_annual_flags(metrics, as_of))
    return result


def since_annual_flags(metrics, as_of):
    """Cash and debt at the latest 10-Q against the last 10-K balance sheet, with the same tags."""
    annual, quarter = metrics.get('10-K', {}), metrics.get('10-Q', {})
    concepts = {}
    debt_keys = ('debt_current', 'debt_noncurrent')
    use_notes = not all(annual.get(k) and quarter.get(k) and annual[k].get('tag') == quarter[k].get('tag') for k in debt_keys)
    if use_notes:
        debt_keys = ('notes_current', 'notes_noncurrent')
    for key, target in (('cash', 'cash_and_cash_equivalents'), (debt_keys[0], 'long_term_debt_current'),
                        (debt_keys[1], 'long_term_debt_noncurrent')):
        prior, current = annual.get(key), quarter.get(key)
        if prior and current and prior['tag'] == current['tag'] and prior['end'] < current['end']:
            concepts[target] = {'tag': current['tag'], 'unit': 'USD', **{slot: {'val': x['value'], 'end': x['end'], 'accn': x['accession'], 'filed': x['filed']}
                                for slot, x in (('prior', prior), ('current', current))}}
    rows = calculate_flags({'as_of': as_of, 'concepts': concepts}, 'facts.json')['flags']
    labels = {'declining_cash': 'Declining cash since the last 10-K (latest 10-Q)',
              'rising_debt': ('Rising notes and loans since the last 10-K (latest 10-Q, defined coverage)' if use_notes
                              else 'Rising debt since the last 10-K (latest 10-Q, defined coverage)')}
    if use_notes:
        expected = {'notes_current': 'us-gaap:NotesPayableCurrent', 'notes_noncurrent': 'us-gaap:LongTermNotesAndLoans'}
        try:
            inputs, totals, dates = [], [], []
            for slot, data, form in (('prior', annual, '10-K'), ('current', quarter, '10-Q')):
                records = [data[key] for key in debt_keys]
                if len({(x['end'], x['accession']) for x in records}) != 1:
                    raise ValueError('Debt components do not share a filing and balance date')
                total = Decimal(0)
                for key, x in zip(debt_keys, records):
                    day, filed = date.fromisoformat(x['end']), date.fromisoformat(x['filed'])
                    value = Decimal(x['value'])
                    if (x.get('tag') != expected[key] or x.get('unit') != 'USD' or x.get('start')
                            or not x.get('accession') or filed < day or filed > date.fromisoformat(as_of)
                            or day > filed or not value.is_finite() or value < 0):
                        raise ValueError('Incompatible notes and loans evidence')
                    total += value
                    inputs.append({'concept': key, 'slot': slot, 'value': str(value), 'unit': 'USD',
                                   'tag': x['tag'], 'start': None, 'end': x['end'],
                                   'accession': x['accession'], 'filed': x['filed'], 'source_file': 'facts.json'})
                totals.append(total)
                dates.append(day)
            if dates[0] >= dates[1]:
                raise ValueError('Balance dates are not increasing')
            change = totals[1] - totals[0]
            debt_row = next(row for row in rows if row['key'] == 'rising_debt')
            debt_row.update(inputs=inputs, value=str(change), status='triggered' if change > 0 else 'no_flag',
                            formula='current notes and loans - prior notes and loans',
                            calculation=f'{totals[1]} - {totals[0]} = {change} USD',
                            note='Current plus noncurrent notes and loans; other obligations are excluded.')
        except (KeyError, TypeError, ValueError, ArithmeticError):
            pass
    return [dict(row, key=row['key'] + '_since_10k', label=labels[row['key']]) for row in rows if row['key'] in labels]


def choose_newest_rating(found, paths, company, cutoff, verifier=validate):
    candidates = [found] if found and found.get('status') != 'unavailable' and found.get('rating_date', '9999') <= str(cutoff) else []
    for path in paths:
        record = read_record(path)
        if record.get('rating_date', '9999') > str(cutoff):
            continue
        checked = verifier(record, company, cutoff)
        if checked.get('status') != 'unavailable':
            checked['discovery_note'] = 'This action came from a locally catalogued agency source.'
            candidates.append(checked)
    return max(candidates, key=lambda x: x['rating_date']) if candidates else {
        'status': 'unavailable', 'reason': 'No verifiable issuer-rating action was found in the limited search.'}


def run(ticker, as_of=None, run_dir=None, rating_file=None, competitor=None):
    ticker = ticker.strip().upper()
    if not bond.TICKER.fullmatch(ticker):
        raise ValueError('Invalid ticker')
    cutoff = date.fromisoformat(as_of) if as_of else date.today()
    if cutoff > date.today():
        raise ValueError('Analysis date cannot be in the future')
    folder = Path(run_dir) if run_dir else ROOT / 'one_desk_runs' / f'CREDIT_{ticker}_{datetime.now().astimezone().strftime("%Y-%m-%d_%H-%M-%S_%f_%z")}'
    folder.mkdir(parents=True, exist_ok=False)
    bond._json(folder / 'run.json', {'ticker': ticker, 'as_of': str(cutoff), 'status': 'running', 'model': model_in_use(), 'model_provider': 'Purdue GenAI Studio'})
    try:
        print(f'Credit desk: resolving {ticker} and finding SEC filings...', flush=True)
        client = SecClient()
        company = bond._resolve(client, ticker)
        rows, submissions_url = submissions(client, company['cik'])
        eligible = [row for row in rows if row.get('filingDate') and row['filingDate'] <= str(cutoff)]
        selected = []
        for form in ('10-K', '10-Q'):
            matching = sorted((row for row in eligible if row['form'] == form), key=lambda x: x['filingDate'], reverse=True)
            if matching:
                selected.append(matching[0])
        if not selected:
            raise ValueError('No eligible 10-K or 10-Q')
        print('Credit desk: downloading dated filings and financial facts...', flush=True)
        filings = [bond._download_filing(client, company['cik'], row, folder) for row in selected]
        facts_url = f'https://data.sec.gov/api/xbrl/companyfacts/CIK{company["cik"]:010d}.json'
        raw = client.json(facts_url)
        bond._json(folder / 'companyfacts.json', raw)
        print('Credit desk: calculating credit measures and saving evidence...', flush=True)
        metrics = extract_metrics(raw, filings)
        clean = [{k: v for k, v in f.items() if k != 'text'} for f in filings]
        facts = {'company': company, 'as_of': str(cutoff), 'filings': clean, 'metrics_by_filing': metrics,
                 'submissions_url': submissions_url, 'companyfacts_url': facts_url}
        bond._json(folder / 'facts.json', facts)
        calculations = calculate_metrics(metrics)
        flags = build_flags(metrics, str(cutoff), raw, clean)
        evidence, _ = bond.evidence_excerpts({f['file']: f['text'] for f in filings}, 180)
        bond._json(folder / 'calculations.json', calculations)
        bond._json(folder / 'financial_flags.json', flags)
        bond._json(folder / 'filing_excerpts.json', evidence)
        catalog = ROOT / 'credit_rating_sources'
        rating_paths = sorted(catalog.glob(f'{ticker}_*.json'))
        default_rating = catalog / f'{ticker}.json'
        if default_rating.is_file():
            rating_paths.append(default_rating)
        print('Credit desk: checking agency rating evidence...', flush=True)
        if rating_file:
            ratings = validate(read_record(rating_file), company, cutoff)
            search = {'status': 'not run', 'note': 'An explicit rating file was provided.', 'candidates': []}
        else:
            found, search = discover_exa(company, cutoff)
            if not found:
                alternate, gdelt_search = discover(company, cutoff)
                found = alternate
                search['fallback'] = gdelt_search
                if alternate:
                    search['note'] += ' A verified action was found through the GDELT fallback.'
            ratings = choose_newest_rating(found, rating_paths, company, cutoff)
        bond._json(folder / 'rating_search.json', search)
        agency_text = ratings.pop('source_text', None)
        if agency_text:
            (folder / 'agency_source.txt').write_text(agency_text, encoding='utf-8')
            ratings['saved_source'] = 'agency_source.txt'
        bond._json(folder / 'agency_ratings.json', ratings)
        print('Credit desk: searching SEC filings for distress leads...', flush=True)
        distress = search_distress_history(client, company, cutoff, folder)
        bond._json(folder / 'distress_mentions.json', distress)
        review = {'status': 'not independently verified', 'findings': [
            'Company-facts inputs need checking against filing statement lines and units.',
            'Filing statement lines have not been established automatically; check each input against the saved filing.',
            'Any agency evidence is a dated action; current status and later actions were not verified.',
            'Maturities, refinancing, covenants and commitments were not assessed.',
            'Distress phrase matches require review; absence of matches does not establish a clean history.']}
        bond._json(folder / 'review.json', review)
        report = render(company, cutoff, clean, metrics, calculations, flags, review, ratings, distress, search)
        from equity_desk.macro_news import build as build_macro_news
        print('Credit desk: gathering macro and company-development evidence...', flush=True)
        report += '\n' + build_macro_news(folder, company, cutoff, report, 'credit', client=client)
        report += '\n[Three-perspective credit review](credit_perspectives.md). The team verifier did not verify this review.\n'
        (folder / 'credit_report.md').write_text(report, encoding='utf-8')
        (folder / 'credit_report_original.md').write_text(report, encoding='utf-8')
        print(f'Credit desk: original report saved at {folder / "credit_report.md"}.', flush=True)
        from credit_perspectives import build_review
        try:
            perspective_status = build_review(folder, company, cutoff, filings, client, competitor)
        except Exception as exc:
            perspective_status = 'incomplete'
            bond._json(folder / 'perspectives_errors.json', {'status': 'incomplete', 'errors': [f'{type(exc).__name__}: {exc}']})
            (folder / 'credit_perspectives.md').write_text('# Three-perspective credit review\n\nThe perspectives could not be generated. See [review errors](perspectives_errors.json). The team verifier did not verify this review.\n', encoding='utf-8')
            print(f'Credit review: could not be generated ({type(exc).__name__}); see review errors.', flush=True)
        append_perspectives(folder, report)
        from investor_briefs import generate_investor_brief
        brief = generate_investor_brief(folder / 'credit_report.md', kind='credit', data_dirs=[folder])
        bond._json(folder / 'run.json', {'ticker': ticker, 'as_of': str(cutoff), 'status': 'complete_with_review_gaps', 'perspectives_status': perspective_status, 'report': 'credit_report.md', 'model': model_in_use(), 'model_provider': 'Purdue GenAI Studio'})
        print(f'Credit brief: {brief}.', flush=True)
        print(f'Credit review: {"some source references need review" if perspective_status != "complete" else "citation text found; claims need review"}; included in {folder / "credit_report.md"}.', flush=True)
        return folder / 'credit_report.md'
    except Exception as exc:
        bond._json(folder / 'run.json', {'ticker': ticker, 'as_of': str(cutoff), 'status': 'error', 'error': f'{type(exc).__name__}: {exc}'})
        raise


DISTRESS_PATTERN = re.compile(r'\b(?:filed for bankruptcy|filed for chapter\s+(?:7|11)|filed a petition for bankruptcy|defaulted on|substantial doubt.{0,180}going concern|unable to continue as a going concern|debt restructuring)\b', re.I)


def past_distress_mentions(filings):
    """Find limited passages for review; matches do not establish an event."""
    results = []
    for filing in filings:
        for number, line in enumerate(filing['text'].splitlines(), 1):
            match = DISTRESS_PATTERN.search(line)
            if match:
                start, end = max(0, match.start() - 300), min(len(line), match.end() + 300)
                results.append({'file': filing['file'], 'line': number, 'text': line[start:end],
                                'filed': filing.get('filed'), 'form': filing.get('form'),
                                'document_type': filing.get('document_type'),
                                'accession': filing.get('accession'), 'url': filing.get('url')})
                if len(results) >= 50:
                    return results
    return results


def search_distress_history(client, company, cutoff, folder):
    """Search SEC filing text for leads, without claiming they establish events."""
    start = date(2001, 1, 1)
    result = {'status': 'complete', 'start': str(start), 'end': str(cutoff), 'total_hits': None,
              'scanned': [], 'mentions': [], 'errors': [], 'max_hits_fetched': 15,
              'query': '"filed for bankruptcy" OR "filed for chapter 11" OR "defaulted on" OR "substantial doubt" OR "unable to continue as a going concern" OR "debt restructuring"'}
    if cutoff < start:
        return result | {'status': 'unavailable', 'errors': ['Analysis date precedes the search start.']}
    params = {'q': result['query'], 'ciks': str(company['cik']).zfill(10), 'dateRange': 'custom',
              'startdt': str(start), 'enddt': str(cutoff), 'forms': '10-K,10-Q,8-K', 'size': 100}
    result['search_url'] = 'https://efts.sec.gov/LATEST/search-index?' + urlencode(params)
    try:
        payload = client.json(result['search_url'])
        hits = payload['hits']['hits']
        total = payload['hits'].get('total', {})
        result['total_hits'] = total.get('value') if isinstance(total, dict) else total
        result['total_relation'] = total.get('relation') if isinstance(total, dict) else None
    except Exception as exc:
        result.update(status='unavailable', errors=[f'SEC full-text search failed: {type(exc).__name__}: {exc}'])
        return result
    candidates = []
    for hit in hits:
        source = hit.get('_source', {})
        filed = source.get('file_date', '')
        if not filed or filed > str(cutoff):
            continue
        ident = hit.get('_id', '')
        if not re.fullmatch(r'\d{10}-\d{2}-\d{6}:[A-Za-z0-9_.-]+', ident):
            continue
        candidates.append((filed, ident, source))
    candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
    history_folder = folder / 'distress_history'
    history_folder.mkdir(exist_ok=True)
    texts = []
    for filed, ident, source in candidates[:result['max_hits_fetched']]:
        accession, document = ident.split(':', 1)
        url = f'https://www.sec.gov/Archives/edgar/data/{company["cik"]}/{accession.replace("-", "")}/{document}'
        filename = f'{accession}_{document}.txt'
        rel = f'distress_history/{filename}'
        try:
            text = text_from_html(client.get(url))
            (history_folder / filename).write_text(text, encoding='utf-8')
            item = {'file': rel, 'filed': filed, 'form': source.get('form'), 'document_type': source.get('file_type'), 'accession': accession, 'url': url, 'text': text}
            texts.append(item)
            result['scanned'].append({k: v for k, v in item.items() if k != 'text'})
        except Exception as exc:
            result['errors'].append(f'{accession} {document}: {type(exc).__name__}: {exc}')
    result['mentions'] = past_distress_mentions(texts)
    if result['errors']:
        result['status'] = 'partial'
    if result['total_relation'] != 'eq' or (result['total_hits'] is not None and result['total_hits'] > len(hits)):
        result['errors'].append('The search returned only a subset of its hits; more recent hits may be absent from the response.')
        result['status'] = 'partial'
    return result


def model_in_use() -> str:
    """The model the credit perspectives use: PURDUE_MODEL in .env, or the desk default."""
    from dotenv import dotenv_values
    return (dotenv_values(ROOT / '.env').get('PURDUE_MODEL') or '').strip() or 'gpt-oss:120b'


def render(company, cutoff, filings, metrics, calculations, flags, review, ratings=None, distress=None, search=None):
    from investor_briefs import credit_bottom_line
    assessment = credit_bottom_line(calculations, flags)
    lines = [f'# Credit Challenge Desk: {company["name"]} ({company["ticker"]})', '',
        f'**Analysis date:** {cutoff}', '',
        f'**Model:** {model_in_use()} (Purdue GenAI Studio)', '',
        '## Credit assessment', '',
        (assessment.removeprefix('Credit bottom line (not a rating): ') if assessment else 'The available evidence does not support a concise credit assessment.'),
        'This is a desk interpretation, not an agency rating or a prediction of default. See the filing measures and evidence gaps below.', '',
        'When the automatic review cannot establish a debt figure, that is a limitation of the review. It does not establish that the company omitted the information from its filings.', '',
        '> **The question:** What do the available filings suggest about this company’s financial cushion and potential pressure on its ability to meet obligations?', '',
        '## A quick guide', '',
        '- **Cash** is money the company reported holding at a particular date.',
        '- **Defined debt** is the limited debt measure used here. It may leave out other obligations.',
        '- **Defined net debt** is defined debt minus cash. A negative result means cash exceeds this limited debt measure; it does not mean the company has no debt.',
        '- **Interest coverage** compares operating income with interest expense. A higher ratio can indicate more room to cover interest, but it is not a cash measure.',
        '- **Cash flow less capital spending** compares cash generated by operations with spending on property and equipment. Other uses of cash still matter.',
        '- **Three perspectives**, at the end of this report, explain the company’s case, the skeptical case, and the judge’s assessment.', '',
        'The desk does not assign a credit rating or predict default. It examines evidence for and against a dated agency view and possible financial pressures. The team verifier did not verify this feature.', '',
        '## Agency rating evidence', '']
    ratings = ratings or {'status': 'unavailable', 'reason': 'No verified issuer-rating action was supplied.'}
    if search:
        lines += [f'**Search:** {search.get("status", "unknown")}. {search.get("note", "")} [Search details](rating_search.json).', '']
    if ratings.get('status') == 'unavailable':
        query = quote_plus(company['name'] + ' Fitch S&P Moody issuer credit rating outlook')
        lines += [f'**Issuer rating: unknown.** {ratings.get("reason", "No verified action was available.")} The desk cannot compare its evidence with an agency rating until a dated issuer action is supplied. [Search Google manually](https://www.google.com/search?q={query}).', '']
    else:
        outlook = f'; outlook {ratings["outlook"]}' if ratings.get('outlook') else ''
        action = f'; latest listed action: {ratings["rating_action"]}' if ratings.get('rating_action') else ''
        saved_label = 'saved Fitch profile fields' if ratings.get('agency') == 'Fitch Ratings' else 'saved page text'
        lines += [f'**{ratings["agency"]}: {ratings["rating"]}** issuer rating; agency source dated {ratings["rating_date"]}{action}{outlook}. **{ratings["status"]}.** [Agency source]({ratings["source"]}); [{saved_label}](agency_source.txt).', '',
                  'This dated agency source is not proof of the current rating. The filing measures below are not the agency’s full methodology and cannot by themselves confirm its rating.', '']
        if ratings.get('discovery_note'):
            lines += [ratings['discovery_note'], '']
        if ratings.get('rationale_quote'):
            words = ratings['rationale_quote'].split()
            excerpt = ' '.join(words[:20]) + ('…' if len(words) > 20 else '')
            lines += ['**Agency rationale at the action date (excerpt):** “' + excerpt + '” See the linked action for its full reasoning.', '']
    lines += ['## Credit interpretation', '',
              'The evidence below can point in different directions. Positive operating income and coverage can support debt-service capacity; persistent cash shortfalls, weakening cash balances, or rising debt can create pressure. These measures do not establish whether distress will occur.', '',
        'Amounts are in USD millions, rounded to two decimals; calculations use unrounded whole-USD inputs. Quarterly operating income and interest cover three months. Quarterly cash flows cover the fiscal year to date and are not annualized.', '', '## What the filings show', '']
    def money(value):
        return f'${Decimal(value) / Decimal(1000000):,.2f} million'
    def amounts(data, *keys):
        return [money(data[k]['value']) for k in keys]
    for filing in filings:
        form = filing['form']
        data = metrics.get(form, {})
        calc = calculations.get(form, {})
        lines += [f'### {form} — period ended {filing["period_end"]}', '']
        if data.get('cash'):
            lines.append(f'- **Cash:** {money(data["cash"]["value"])} at {data["cash"]["end"]}. The filing does not establish the current balance.')
        else:
            lines.append('- **Cash:** unknown; a compatible cash-and-equivalents balance was not established.')
        if calc.get('defined_debt_usd') is not None:
            current, noncurrent = amounts(data, 'debt_current', 'debt_noncurrent')
            lines.append(f'- **Defined long-term debt:** {current} current + {noncurrent} noncurrent = {money(calc["defined_debt_usd"])}. This measure can omit other borrowings and obligations.')
            if calc.get('net_debt_usd') is not None:
                lines.append(f'- **Defined net debt:** {money(calc["defined_debt_usd"])} debt − {money(data["cash"]["value"])} cash = {money(calc["net_debt_usd"])}. This is not a complete measure of obligations.')
        elif calc.get('notes_and_loans_usd') is not None:
            current, noncurrent = amounts(data, 'notes_current', 'notes_noncurrent')
            lines.append(f'- **Notes payable and long-term notes and loans:** {current} current + {noncurrent} noncurrent = {money(calc["notes_and_loans_usd"])}. These specific categories are not a complete debt schedule and may differ from the defined long-term debt measure.')
            if calc.get('notes_and_loans_less_cash_usd') is not None:
                lines.append(f'- **Those notes and loans less cash:** {money(calc["notes_and_loans_usd"])} − {money(data["cash"]["value"])} = {money(calc["notes_and_loans_less_cash_usd"])}. Other borrowings and obligations may be omitted.')
            lines.append('- **Defined long-term debt:** unknown; the separate current and noncurrent long-term debt inputs were not established.')
        else:
            lines.append('- **Defined debt and net debt:** unknown; compatible debt components were not established. Missing debt is not zero.')
        coverage = calc.get('interest_coverage_x')
        if coverage is not None:
            op, interest = amounts(data, 'operating_income', 'interest_expense')
            interpretation = 'Operating income was negative.' if Decimal(data['operating_income']['value']) < 0 else ('Operating income was less than interest expense.' if Decimal(coverage) < 1 else 'Operating income exceeded interest expense.' if Decimal(coverage) > 1 else 'Operating income equaled interest expense.')
            lines.append(f'- **Interest coverage:** {op} operating income ÷ {interest} interest expense = {Decimal(coverage):,.2f}× for {data["operating_income"]["start"]} to {data["operating_income"]["end"]}. {interpretation} This accounting ratio does not show cash available to pay interest.')
        else:
            lines.append('- **Interest coverage:** unknown; matching operating income and positive interest expense were not both established for the same period.')
        fcf = calc.get('operating_cash_flow_less_capex_usd')
        if fcf is not None:
            ocf, capex = amounts(data, 'cash_from_operations', 'capex')
            meaning = 'Capital spending exceeded operating cash flow' if Decimal(fcf) < 0 else 'Operating cash flow exceeded capital spending' if Decimal(fcf) > 0 else 'Operating cash flow equaled capital spending'
            lines.append(f'- **Operating cash flow less capital spending:** {ocf} − {capex} = {money(fcf)} for {data["cash_from_operations"]["start"]} to {data["cash_from_operations"]["end"]}. {meaning}. This does not establish the cause or how the difference was funded.')
        else:
            lines.append('- **Operating cash flow less capital spending:** unknown; compatible cash-flow and capital-spending inputs were not both established.')
        lines.append('')
    if not filings:
        lines.append('No eligible annual or quarterly filing was found; no financial measures can be calculated.')
    annual = calculations.get('10-K', {})
    coverage = annual.get('interest_coverage_x')
    cashflow = annual.get('operating_cash_flow_less_capex_usd')
    lines += ['', '## Evidence to weigh against the agency view', '',
              'These observations are the desk’s interpretation, not the agency’s rating decision. They are not sufficient to validate or reproduce the rating.', '']
    if coverage is not None and Decimal(coverage) >= 1:
        lines.append(f'- **Potential support:** Annual operating income covered reported interest expense {Decimal(coverage):,.2f} times. It is an accounting measure, not cash available for debt service.')
    elif coverage is not None:
        lines.append(f'- **Pressure:** Annual operating income covered interest expense {Decimal(coverage):,.2f} times, below 1.00. This does not by itself establish distress.')
    else:
        lines.append('- **Interest cushion:** Unknown; compatible annual inputs are unavailable.')
    if cashflow is not None and Decimal(cashflow) >= 0:
        lines.append(f'- **Potential support:** Annual operating cash flow less capital spending was {money(cashflow)}. Other uses of cash are not included.')
    elif cashflow is not None:
        lines.append(f'- **Pressure:** Annual operating cash flow less capital spending was {money(cashflow)}. Persistent shortfalls could increase funding needs; the result does not establish the cause.')
    else:
        lines.append('- **Funding gap:** Unknown; compatible annual cash-flow inputs are unavailable.')
    lines += ['', '## Possible future pressure', '']
    if cashflow is not None and Decimal(cashflow) < 0:
        lines.append('- Annual operating cash flow was below capital spending. If that gap persists, the company may need to use cash, raise financing, sell assets, or reduce spending; the calculation does not establish which action it will take.')
    elif cashflow is not None:
        lines.append('- Annual operating cash flow covered the reported capital spending measure. This does not establish that future cash flow will cover debt maturities, dividends, or other obligations.')
    else:
        lines.append('- Future funding pressure cannot be assessed from cash flow and capital spending because compatible inputs are missing.')
    if coverage is not None and Decimal(coverage) < 1:
        lines.append('- Annual operating income was below interest expense; sustained weakness could put more pressure on debt service. This ratio is not a cash-flow forecast.')
    elif coverage is not None:
        lines.append('- Annual operating income covered interest expense on this accounting measure. A fall in operating income or rise in interest expense could reduce that cushion.')
    else:
        lines.append('- The annual interest coverage cushion is unknown.')
    lines += ['', '## Past financial distress', '']
    if isinstance(distress, dict):
        lines.append(f'SEC full-text search from {distress["start"]} to {distress["end"]}; status: **{distress["status"]}**. Search hits: {distress.get("total_hits") if distress.get("total_hits") is not None else "unknown"}; documents opened: {len(distress.get("scanned", []))}. [Search details](distress_mentions.json).')
        lines.append('The desk checks up to 15 of the most recently filed returned documents for a limited set of phrases. A filing can discuss a different company, a hypothetical event, or an event from an earlier date. The filing date is not necessarily the event date. This search cannot establish the last time the issuer experienced distress.')
        mentions = distress.get('mentions', [])
        if mentions:
            lines.append('**Most recent matching passages for review** (not verified distress events):')
            for item in mentions[:5]:
                lines.append(f'- Filed {item.get("filed")}, {item.get("form")}, document {item.get("document_type") or "unknown"}, accession {item.get("accession")}; [saved document]({item["file"]}), line {item["line"]}: {item["text"]}')
        elif distress['status'] == 'unavailable':
            lines.append('Historical filing search was unavailable; no conclusion about past distress is possible.')
        else:
            lines.append('No matching passage was found in the opened documents. This does not establish that the company has no history of distress.')
        if distress.get('errors'):
            lines += ['- Search limitation: ' + error for error in distress['errors']]
    else:
        lines.append('Historical search has not been run. No conclusion about past distress is possible.')
    lines += ['', '## Financial flags', '', 'These flags prompt investigation; they do not establish distress. [Detailed flag evidence](financial_flags.json).', '']
    status = {'triggered': 'Triggered', 'no_flag': 'No flag for the checked dates', 'insufficient_evidence': 'Unknown'}
    for flag in flags.get('flags', []):
        detail = flag.get('note') or 'Compatible inputs were not established.'
        if flag.get('value') is not None and flag.get('inputs'):
            evidence = '; '.join(f'{x["concept"].replace("_", " ")} {money(x["value"])} ({x.get("start") or "as of"} to {x["end"]})' for x in flag['inputs'])
            detail = f'{evidence}. Calculated change or difference: {money(flag["value"])}.'
        lines.append(f'- **{flag["label"]}: {status.get(flag.get("status"), "Unknown")}.** {detail}')
    quarter = metrics.get('10-Q', {})
    driver_labels = (('cash_from_operations', 'Operating cash flow'),
                     ('investing_cash_flow', 'Net investing cash flow'),
                     ('acquisition_payments', 'Cash paid for business acquisitions, net of cash acquired'),
                     ('capex', 'Payments for property and equipment'),
                     ('financing_cash_flow', 'Net financing cash flow'),
                     ('debt_proceeds', 'Debt issuance proceeds'),
                     ('debt_repayments', 'Debt principal repayments'))
    lines += ['', '### Cash and debt movements since the annual filing', '',
              'The latest available year-to-date cash flows provide context for the balance-sheet changes above. Acquisition payments and other component flows are included in their respective net cash flows; do not add them again. Cash flow totals can include restricted cash and other movements, so they may not reconcile directly to the cash balance change.', '']
    found_driver = False
    for key, label in driver_labels:
        item = quarter.get(key)
        if not item or not item.get('start') or not item.get('end'):
            continue
        found_driver = True
        source = next((f for f in filings if f.get('accession') == item.get('accession')), None)
        link = f'[{source["form"]} filed {source["filed"]}]({source["file"]})' if source else '[SEC company facts](companyfacts.json)'
        lines.append(f'- {label}: {money(item["value"])}; {item["start"]} to {item["end"]}, {link}; {item["tag"]} ([source facts](companyfacts.json)).')
    if not found_driver:
        lines.append('Year-to-date cash-flow components were not established from the selected filing.')
    proceeds, repayments = quarter.get('debt_proceeds'), quarter.get('debt_repayments')
    if (proceeds and repayments and proceeds.get('start') == repayments.get('start')
            and proceeds.get('end') == repayments.get('end')
            and proceeds.get('accession') == repayments.get('accession')):
        net_proceeds = Decimal(proceeds['value']) - Decimal(repayments['value'])
        lines.append(f'- Net debt issuance less debt repayments: {money(proceeds["value"])} - {money(repayments["value"])} = {money(net_proceeds)} for {proceeds["start"]} to {proceeds["end"]}. This is cash-flow context, not a complete reconciliation of the debt balance change; other debt instruments and noncash changes may apply. [Source facts](companyfacts.json).')
    lines += ['', '## Evidence and limits', '',
              'Agency evidence comes from a limited web search, a supplied action, or a locally catalogued fallback. See [search results and status](rating_search.json). This is not a comprehensive rating search. A missing rating does not mean the issuer is unrated. A bond rating is not an issuer rating. Maturities, refinancing, covenants and commitments were not assessed.', '',
              'Inputs below come from SEC company facts. Their tags, accessions, periods and exact whole-USD values are saved in [facts.json](facts.json) and [companyfacts.json](companyfacts.json). A filing statement line is not established automatically; check the linked filing.']
    for filing in filings:
        lines += ['', f'### {filing["form"]} source details', '']
        for key, x in metrics.get(filing['form'], {}).items():
            lines.append(f'- {key.replace("_", " ")}: {int(Decimal(x["value"])):,} USD; {x["start"] or "as of"} to {x["end"]}; [{x["tag"]}](companyfacts.json), `{x["source_pointer"]}`; accession {x["accession"]}.')
    lines += ['', '## Filings', '']
    lines += [f'- [{f["form"]} filed {f["filed"]}, period {f["period_end"]}]({f["url"]}); [saved text]({f["file"]}).' for f in filings]
    lines += [f'- {form}: unknown; no eligible filing found by the analysis date.' for form in ('10-K', '10-Q') if not any(f['form'] == form for f in filings)]
    lines += ['', '[FINRA corporate and agency bonds](https://www.finra.org/finra-data/fixed-income/corp-and-agency): manual bond research only; not a complete debt schedule.', '']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ticker')
    parser.add_argument('--as-of', help='Analysis date YYYY-MM-DD')
    parser.add_argument('--rating-file', help='JSON record for a public agency issuer-rating action')
    parser.add_argument('--competitor', help='Optional competitor ticker for the simulated rival CFO')
    args = parser.parse_args()
    try:
        print('Credit report:', run(args.ticker, args.as_of, rating_file=args.rating_file, competitor=args.competitor))
        return 0
    except Exception as exc:
        print(f'Credit desk failed: {type(exc).__name__}: {exc}')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
