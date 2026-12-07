"""Independent, source-linked simulated perspectives on a saved credit report."""
import json
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Literal

from dotenv import dotenv_values
from google.genai import types
from pydantic import BaseModel, Field

import bond_risk as bond

ROOT = Path(__file__).resolve().parent

class Claim(BaseModel):
    kind: Literal['fact', 'calculation', 'judgment', 'scenario', 'unverifiable']
    text: str = Field(min_length=1)
    source_file: str = ''
    quote: str = ''
    evidence_id: str = Field(description='Exact evidence_catalog identifier for this claim; use an empty string only when no evidence supports it.')
    evidence_ids: list[str] = Field(default_factory=list, description='Additional evidence IDs when a claim or calculation needs more than one passage.')

class Perspective(BaseModel):
    takeaway: Claim | None = Field(default=None, description='One plain-English conclusion for an individual investor, with evidence IDs.')
    findings: list[Claim] = Field(min_length=1)
    challenge: list[Claim] = Field(min_length=1)
    future_pressure: list[Claim] = Field(min_length=1)
    unresolved_questions: list[str] = Field(min_length=1)

ROLES = {
    'company_cfo': 'Simulated company CFO: examine strongest evidence of financial strength and challenge overstated risks.',
    'rival_cfo': 'Simulated rival CFO: scrutinize weaknesses and competitive threats. You may discuss hypothetical benefits to a rival, clearly labeled.',
    'credit_review_judge': 'Credit Review Judge: lead with a clear, evidence-based overall judgment on credit strengths and pressures; weigh both CFO arguments, decide which are better supported, and explain the reasons and limits.',
}
RULES = '''Review the credit report and provided saved evidence. You are a simulated viewpoint, never an actual executive. Do not assign a credit rating. For each finding, challenge, and future pressure provide a kind and text. Support factual, calculated, and judgment claims with relevant saved evidence. Report period, currency, units, inputs and formula where relevant. Label judgments, scenarios and unverifiable claims with their respective kind; cite evidence when available. Challenge at least one claim or gap where evidence permits; otherwise explicitly explain the evidence gap. Give unresolved questions. Do not invent facts. The Credit Review Judge must compare both CFO arguments against original evidence, state which arguments are better supported and why, consider strengths and risks, and explain where evidence does not support a decision. CFO statements are arguments, not evidence; do not rely on their citations without checking the saved sources. If a CFO output is unavailable or fails source checks, say so and do not treat it as verified.'''

EVIDENCE_RULES = '''For claims grounded in evidence, select an evidence_id from evidence_catalog. Copy the identifier exactly; the application will attach the saved source and exact passage. Leave source_file and quote empty when using an evidence_id. The selected passage must support the specific claim, not just mention the same company or metric. If no passage supports a claim, do not invent a citation: label the claim unverifiable or scenario, and explain the missing information in unresolved_questions. Still provide your perspective with whatever evidence is available. An evidence ID establishes only the location of a passage, not that it proves your interpretation. A calculation must include its inputs, formula, period and units; if the necessary evidence is unavailable, state the gap. Identify periods by their actual start and end dates. Do not infer a fiscal-quarter number from a calendar month; use a fiscal-quarter label only if a source explicitly supplies it. Do not compare a full-year flow with a quarterly or year-to-date flow to infer growth or decline; use matching durations and comparable periods, or state that the comparison is unavailable. Do not describe defined long-term debt as total debt. Express a reasoned overall view without filling evidence gaps with invented facts.'''
EVIDENCE_RULES += ''' Cite the level of a balance separately from its change; a change in cash is not the total cash balance. Do not call a fiscal-year-end to later-quarter change year-over-year. Cite every figure in a factual claim. For a calculation or comparison using multiple passages, put the first ID in evidence_id and all additional IDs in evidence_ids. If the evidence does not support a claim, state the limitation. The judge must assess whether each CFO's cited evidence actually supports its argument, and must point out incompatible periods or unsupported calculations.'''
EVIDENCE_RULES += ''' Write for an individual investor with no finance training. Supply a takeaway field as one or two short, direct sentences: say what the evidence suggests about the company's ability to manage its financial obligations and why that matters. For the judge, give a balanced conclusion that identifies the stronger argument and the main remaining uncertainty. Cite the takeaway like any other claim. Explain technical terms in ordinary words on first use. For each finding and pressure, say what it means to an investor, not just a ratio or raw number. Use at most four findings, two challenges, two future pressures, and three unresolved questions. Do not put evidence IDs in narrative text; the application adds source links. Do not imply an unverified fact in an unresolved question. Keep claims concise, use concrete figures with units and dates only when supported, and distinguish a potential scenario from an established fact. Do not invent certainty or recommend a trade.'''

EVIDENCE_RULES += ''' For a change in cash or debt between two dates, cite both balances and also the financial_flags.json passage whose calculation states that change, in evidence_ids.'''

def evidence_catalog(sources):
    """Expose short, exact passages with stable IDs and paths to saved evidence."""
    catalog = {}
    for file, text in sources.items():
        lines = text.splitlines(keepends=True)
        snippets = []
        if file.endswith('.json'):
            covered = -1
            for i, line in enumerate(lines):
                # Start a new passage only after the last one ends, so overlapping copies do not use up the limit.
                if i > covered and re.search(r'"(?:value|end|start|unit|filed|interest_coverage_x|net_debt_usd|defined_debt_usd|operating_cash_flow_less_capex_usd|notes_and_loans_usd)"', line):
                    snippets.append(''.join(lines[max(0, i-2):min(len(lines), i+5)])[:1200])
                    covered = i + 4
        else:
            snippets = [line[:1000] for line in lines if len(line.strip()) >= 30]
        for snippet in snippets[:50]:
            if snippet.strip():
                ident = f'E{len(catalog)+1:03d}'
                catalog[ident] = {'source_file': file, 'quote': snippet}
    return catalog


def claim_source_issues(claim, catalog, sources):
    """Flag specific problems; this is not a general proof of entailment."""
    needs = claim.kind in ('fact', 'calculation', 'judgment') or claim.source_file or claim.quote or claim.evidence_id or claim.evidence_ids
    if not needs:
        return []
    if (claim.evidence_id and claim.evidence_id not in catalog) or not claim.source_file or claim.source_file not in sources or not claim.quote or claim.quote not in sources.get(claim.source_file, ''):
        return ['missing or invalid saved-source reference or exact quote']
    issues = []
    quote_text = claim.quote
    for ident in claim.evidence_ids:
        entry = catalog.get(ident)
        if not entry or entry['source_file'] not in sources or entry['quote'] not in sources[entry['source_file']]:
            issues.append(f'invalid additional evidence ID {ident}')
        else:
            quote_text += '\n' + entry['quote']
    # Match explicitly dollar-denominated amounts, allowing normal rounding.
    # A single cited excerpt must contain the figures it is being used to support.
    amounts = re.findall(r'\$\s*([\d,]+(?:\.\d+)?)\s*(billion|million|bn|mn|[bm])?\b', claim.text, re.I)
    quote_numbers = []
    for token in re.findall(r'(?<![\w])\d[\d,]*(?:\.\d+)?', quote_text):
        try:
            quote_numbers.append(Decimal(token.replace(',', '')))
        except InvalidOperation:
            continue
    scales = {'billion': Decimal(10)**9, 'bn': Decimal(10)**9, 'b': Decimal(10)**9,
              'million': Decimal(10)**6, 'mn': Decimal(10)**6, 'm': Decimal(10)**6, '': Decimal(1)}
    for raw, suffix in amounts:
        number = Decimal(raw.replace(',', ''))
        scale = scales[suffix.lower()]
        target = number * scale
        decimals = len(raw.split('.', 1)[1]) if '.' in raw else 0
        tolerance = scale * (Decimal(10) ** -decimals) / 2 if suffix else Decimal(0)
        # Sources can present dollar figures in whole units or the same scaled unit.
        if not any(abs(q - target) <= tolerance or (suffix and abs(q * scale - target) <= tolerance) for q in quote_numbers):
            issues.append(f'dollar amount ${raw}{suffix} is not present in the cited passage')
    has_balance_source = any('cash' in catalog.get(i, {}).get('quote', '').lower() and '"value"' in catalog.get(i, {}).get('quote', '').lower() and '"end"' in catalog.get(i, {}).get('quote', '').lower() for i in claim.evidence_ids)
    if claim.source_file == 'financial_flags.json' and not has_balance_source and re.search(r'cash\s+(?:balance|buffer|cushion)', claim.text, re.I) and '"calculation"' in claim.quote and re.search(r'cash', claim.quote, re.I):
        issues.append('a cash-change calculation does not by itself establish the cash balance or buffer')
    start = re.search(r'"start"\s*:\s*"(\d{4}-\d{2}-\d{2})"', claim.quote)
    end = re.search(r'"end"\s*:\s*"(\d{4}-\d{2}-\d{2})"', claim.quote)
    if start and end:
        try:
            duration = (date.fromisoformat(end.group(1)) - date.fromisoformat(start.group(1))).days
            if duration >= 330 and re.search(r'\b(?:nine|9)[\s\-‑–]*month', claim.text, re.I) and re.search(r'\b(?:growth|grew|declin|slowed|fell|rose|increase|decrease)', claim.text, re.I):
                issues.append('an annual flow is being used in a nine-month growth comparison')
        except ValueError:
            issues.append('cited passage contains an invalid period date')
    if re.search(r'\b(?:year.end|fiscal.year.end|FY.end)\b.{0,100}\b(?:quarter|Q[1-4])\b.{0,100}\b(?:year.over.year|YoY)\b', claim.text, re.I):
        issues.append('a year-end to later-quarter change is not automatically year-over-year')
    return issues


def resolve_claim_sources(output, catalog, sources):
    failures = []
    sections = [('takeaway', [output.takeaway] if output.takeaway else [])] + [(name, getattr(output, name)) for name in ('findings', 'challenge', 'future_pressure')]
    for section, claims in sections:
        for index, claim in enumerate(claims, 1):
            if claim.evidence_id in catalog:
                claim.source_file = catalog[claim.evidence_id]['source_file']
                claim.quote = catalog[claim.evidence_id]['quote']
            failures.extend(f'{section} item {index}: {reason}' for reason in claim_source_issues(claim, catalog, sources))
    return failures


def select_competitor(client, company, cutoff, filings, supplied, folder):
    """Only choose an automatic rival when a dated issuer filing names it in competition text."""
    result = {'method': 'generic', 'ticker': None, 'reason': 'No specific competitor established from dated evidence.'}
    try:
        candidate = supplied.strip().upper() if supplied else None
        evidence = None
        if candidate:
            if not bond.TICKER.fullmatch(candidate) or candidate == company['ticker']:
                raise ValueError('Competitor ticker is invalid or equals the issuer ticker')
        else:
            directory = client.json('https://www.sec.gov/files/company_tickers.json')
            for filing in filings:
                for line in filing['text'].splitlines():
                    if not re.search(r'compet(?:e|es|itor|ition)', line, re.I):
                        continue
                    lower_line = line.lower()
                    for row in directory.values():
                        ticker = str(row.get('ticker', '')).upper()
                        name = str(row.get('title', '')).strip()
                        if not name or name.lower() not in lower_line:
                            continue
                        # Generic words such as "enterprise" are not company identification.
                        distinctive = re.sub(r'\s+(?:CORP(?:ORATION)?|INC(?:ORPORATED)?|L\.?P\.?|LTD|PLC|CO(?:MPANY)?)\.?$', '', name, flags=re.I).strip()
                        generic = {'enterprise', 'international', 'american', 'global', 'united', 'national', 'first', 'general', 'technology', 'services'}
                        # Require the SEC's full registered name. A short name such as
                        # "Strategy" can be an ordinary word in the filing.
                        pattern = r'\b' + re.escape(name) + r'(?=\W|$)'
                        name_match = re.search(pattern, line, re.I) if len(distinctive) >= 5 and distinctive.lower() not in generic else None
                        terms = list(re.finditer(r'compet(?:e|es|itor|ition)', line, re.I))
                        if ticker != company['ticker'] and name_match and any(abs(m.start() - name_match.start()) < 250 and not re.search(r'[.!?]', line[min(m.start(), name_match.start()):max(m.start(), name_match.start())]) for m in terms):
                            candidate = ticker
                            term = min(terms, key=lambda m: abs(m.start() - name_match.start()))
                            start = max(0, min(term.start(), name_match.start()) - 200)
                            end = min(len(line), max(term.end(), name_match.end()) + 200)
                            evidence = {'source_file': filing['file'], 'filed': filing['filed'], 'url': filing['url'], 'quote': line[start:end]}
                            break
                    if candidate:
                        break
                if candidate:
                    break
        if candidate:
            rival = bond._resolve(client, candidate)
            from credit_desk import submissions
            rows, url = submissions(client, rival['cik'])
            rows = sorted((r for r in rows if r.get('filingDate') and r['filingDate'] <= str(cutoff) and r['form'] in ('10-K', '10-Q')), key=lambda r: r['filingDate'], reverse=True)
            if not rows:
                raise ValueError('No eligible competitor filing')
            rival_folder = folder / 'competitor'
            rival_folder.mkdir(exist_ok=True)
            filing = bond._download_filing(client, rival['cik'], rows[0], rival_folder)
            result = {'method': 'supplied' if supplied else 'automatic', 'ticker': candidate, 'company': rival,
                      'selection_evidence': evidence, 'submissions_url': url,
                      'filing': {k: ('competitor/' + v if k == 'file' else v) for k, v in filing.items() if k != 'text'}}
    except Exception as exc:
        result['reason'] = f'Competitor source check failed: {type(exc).__name__}: {exc}'
        result['source_error'] = True
        result['requested_ticker'] = supplied
    bond._json(folder / 'competitor_selection.json', result)
    return result


JSON_FRAGMENT = re.compile(r'^\s*"?[A-Za-z_]+"\s*:')


def readable_questions(questions):
    """Drop JSON pieces (such as 'kind": "unresolved_question"') and repeats that the model put in the list."""
    kept = []
    for question in questions:
        text = question.strip()
        if text.startswith('{'):
            try:
                parsed = json.loads(text)
                text = str(parsed.get('text', '')).strip() if isinstance(parsed, dict) else ''
            except (ValueError, TypeError):
                continue
        elif re.fullmatch(r'[\[\]{},\s]+', text):
            continue
        if text and not JSON_FRAGMENT.match(text) and text not in kept:
            kept.append(text)
    return kept


def build_review(folder, company, cutoff, filings, client, competitor=None, model_client=None):
    folder = Path(folder)
    print('Credit review: checking competitor evidence...', flush=True)
    selection = select_competitor(client, company, cutoff, filings, competitor, folder)
    print(f"Credit review: rival is {selection.get('ticker') or 'generic'}.", flush=True)
    errors = [selection['reason']] if selection.get('source_error') else []
    sources = {}
    for name in ['facts.json', 'calculations.json', 'financial_flags.json', 'filing_excerpts.json', 'agency_ratings.json', 'agency_source.txt']:
        path = folder / name
        if path.is_file():
            sources[name] = path.read_text(encoding='utf-8')[:30000]
    # The filing excerpts contain source pointers; include selected filing text in manageable chunks.
    for filing in filings:
        sources[filing['file']] = filing['text'][:15000]
    if selection.get('filing'):
        name = selection['filing']['file']
        sources[name] = (folder / name).read_text(encoding='utf-8')[:15000]
    report = (folder / 'credit_report.md').read_text(encoding='utf-8')
    catalog = evidence_catalog(sources)
    bond._json(folder / 'perspectives_evidence_catalog.json', catalog)
    settings = dotenv_values(ROOT / '.env')
    key = (settings.get('PURDUE_API_KEY') or '').strip()
    model = (settings.get('PURDUE_MODEL') or '').strip() or 'gpt-oss:120b'
    if model_client is None and key:
        from equity_desk.equity_research_roles import ProviderRouter
        model_client = ProviderRouter(None, key, model)
    outputs = {}
    source_failures = {}
    cfo_arguments = {}
    for role, instruction in ROLES.items():
        print(f'Credit review: {instruction.split(":")[0]} is analyzing the evidence...', flush=True)
        payload = {'role': instruction, 'rules': RULES + '\n' + EVIDENCE_RULES, 'analysis_date': str(cutoff), 'company': company,
                   'competitor_selection': selection, 'credit_report': report, 'evidence_catalog': catalog}
        if role == 'credit_review_judge':
            payload['cfo_perspectives'] = cfo_arguments
        bond._json(folder / f'{role}_input.json', payload)
        try:
            if model_client is None:
                raise ValueError('PURDUE_API_KEY is missing or empty')
            response = model_client.models.generate_content(model=model, contents=json.dumps(payload, ensure_ascii=False),
                config=types.GenerateContentConfig(system_instruction=instruction + '\n' + RULES + '\n' + EVIDENCE_RULES, response_mime_type='application/json', response_schema=Perspective))
            bond._json(folder / f'{role}_response.json', {'parsed': response.parsed, 'text': getattr(response, 'text', None)})
            output = Perspective.model_validate(response.parsed) if response.parsed is not None else Perspective.model_validate_json(response.text)
            failures = resolve_claim_sources(output, catalog, sources)
            if failures:
                bond._json(folder / f'{role}_first_output.json', output.model_dump())
                repair = dict(payload, previous_output=output.model_dump(), source_check_errors=failures,
                    correction='Revise the listed items using real evidence IDs. If evidence is unavailable, state the gap as unverifiable or a hypothetical scenario and leave the evidence ID, source file, and quote blank. Preserve supported arguments. Do not invent evidence.')
                bond._json(folder / f'{role}_retry_input.json', repair)
                print(f'Credit review: {instruction.split(":")[0]} is correcting source references...', flush=True)
                try:
                    retry = model_client.models.generate_content(model=model, contents=json.dumps(repair, ensure_ascii=False),
                        config=types.GenerateContentConfig(system_instruction=instruction + '\n' + RULES + '\n' + EVIDENCE_RULES, response_mime_type='application/json', response_schema=Perspective))
                    revised = Perspective.model_validate(retry.parsed) if retry.parsed is not None else Perspective.model_validate_json(retry.text)
                    revised_failures = resolve_claim_sources(revised, catalog, sources)
                    bond._json(folder / f'{role}_retry_output.json', revised.model_dump())
                    if len(revised_failures) < len(failures):
                        output, failures = revised, revised_failures
                except Exception as retry_error:
                    bond._json(folder / f'{role}_retry_error.json', {'error': f'{type(retry_error).__name__}: {retry_error}'})
            bond._json(folder / f'{role}_output.json', output.model_dump())
            outputs[role] = output
            if role != 'credit_review_judge':
                cfo_arguments[role] = {'output': output.model_dump(), 'source_check': 'pending'}
            if failures:
                source_failures[role] = failures
                if role in cfo_arguments:
                    cfo_arguments[role]['source_check'] = 'failed'
                raise ValueError('; '.join(failures))
            if role in cfo_arguments:
                cfo_arguments[role]['source_check'] = 'passed exact-quote check only; claims not verified'
            print(f'Credit review: {instruction.split(":")[0]} completed; source quotes matched.', flush=True)
        except Exception as exc:
            if role != 'credit_review_judge' and role not in cfo_arguments:
                cfo_arguments[role] = {'output': None, 'source_check': 'unavailable'}
            errors.append(f'{role}: {type(exc).__name__}: {exc}')
            print(f'Credit review: {instruction.split(":")[0]} needs attention; see review errors.', flush=True)
    status = 'incomplete' if errors or len(outputs) != 3 else 'complete'
    bond._json(folder / 'perspectives_errors.json', {'status': status, 'errors': errors})
    display_status = 'Source references need review; see [details](perspectives_errors.json)' if errors else 'Citation text found; claims and calculations require review'
    lines = ['# Three perspectives on credit risk', '', f'**{company["name"]} ({company["ticker"]})**  |  Analysis date: {cutoff}', '',
             'These simulated roles look at the company’s ability to manage its financial obligations. They are not actual executive statements or a recommendation to buy or sell.', '',
             f'**Evidence check:** {display_status}. A source match does not prove an interpretation or calculation. The team verifier did not verify this review.', '',
             f"**Rival used:** {selection.get('ticker') or 'generic rival CFO'}. [How the rival was selected](competitor_selection.json).", '']
    role_explanations = {'company_cfo': 'The company’s case: what may support its financial position.',
                         'rival_cfo': 'The skeptical case: what could weaken its position.',
                         'credit_review_judge': 'The judge weighs both arguments and explains what matters most.'}
    section_titles = {'findings': 'What supports this view', 'challenge': 'What this view questions', 'future_pressure': 'What could change'}
    def format_claim(c):
        issues = claim_source_issues(c, catalog, sources)
        matched = bool((not c.evidence_id or c.evidence_id in catalog) and c.source_file and c.source_file in sources and c.quote and c.quote in sources[c.source_file])
        references = []
        if matched:
            references.append(f'[Source{(" " + c.evidence_id) if c.evidence_id else ""}]({c.source_file})')
        for ident in c.evidence_ids:
            entry = catalog.get(ident)
            if entry and entry['source_file'] in sources and entry['quote'] in sources[entry['source_file']]:
                references.append(f'[Source {ident}]({entry["source_file"]})')
        note = f' **{c.kind.capitalize()}.**' if c.kind in ('scenario', 'unverifiable') else ''
        warning = ' **Source check failed; unverified.** ' + '; '.join(issues) + '.' if issues else ''
        citation = ' ' + ' · '.join(references) if references else ''
        return f'{c.text}{note}{warning}{citation}'
    for role, instruction in ROLES.items():
        lines += ['---', '', f'## {instruction.split(":")[0]}', '', f'*{role_explanations[role]}*', '']
        if role not in outputs:
            lines += ['This perspective could not be generated. See [review errors](perspectives_errors.json).', '']
            continue
        output = outputs[role]
        if role in source_failures:
            lines += ['**Some claims in this perspective need source checks. Treat marked claims as unverified.**', '']
        takeaway = output.takeaway or output.findings[0]
        lines += ['### In plain English', '', format_claim(takeaway), '']
        for section in ('findings', 'challenge', 'future_pressure'):
            lines += [f'### {section_titles[section]}', '']
            for c in getattr(output, section):
                if output.takeaway is None and section == 'findings' and c is takeaway:
                    continue
                lines.append(f'- {format_claim(c)}')
            lines.append('')
        lines += ['### What we still need to know', ''] + [f'- {q}' for q in readable_questions(output.unresolved_questions)] + ['']
    lines += ['---', '', '[View the evidence passages](perspectives_evidence_catalog.json) · [Review source-check details](perspectives_errors.json)', '']
    (folder / 'credit_perspectives.md').write_text('\n'.join(lines), encoding='utf-8')
    return status


