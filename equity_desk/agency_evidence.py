"""Validate a user-supplied dated issuer-rating action against a public agency page."""
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup


def discover(company, cutoff, get=None, articles_override=None):
    """Search GDELT news and inspect public S&P actions; never trust a search snippet as a rating."""
    get = get or requests.get
    cutoff = date.fromisoformat(str(cutoff))
    today = date.today()
    audit = {'provider': 'GDELT DOC 2.0', 'status': 'searched', 'candidates': [],
             'note': 'A limited news index search cannot establish the latest or current rating.'}
    if articles_override is None and cutoff < today - timedelta(days=89):
        audit.update(status='unavailable', note='GDELT article search covers only a recent rolling window; the historical date is outside it.')
        return None, audit
    # Query the issuer by its SEC name; do not interpolate untrusted search operators.
    issuer = re.sub(r'[^A-Za-z0-9 &.-]', '', company['name']).strip()
    issuer_phrase = re.sub(r'\s+(?:CORPORATION|CORP|INCORPORATED|INC|COMPANY|CO|PLC|LTD)\.?$', '', issuer, flags=re.I).strip()
    query = f'"{issuer_phrase}" ("issuer credit rating" OR "credit rating")'
    try:
        response = get('https://api.gdeltproject.org/api/v2/doc/doc',
                       params={'query': query, 'mode': 'artlist', 'format': 'json', 'maxrecords': 30,
                               'startdatetime': (max(today - timedelta(days=89), cutoff - timedelta(days=89))).strftime('%Y%m%d') + '000000',
                               'enddatetime': cutoff.strftime('%Y%m%d') + '235959', 'sort': 'DateDesc'},
                       timeout=12, headers={'User-Agent': 'CreditEvidenceDesk/1.0'}) if articles_override is None else None
        if response is not None:
            response.raise_for_status()
        articles = response.json().get('articles', []) if response is not None else articles_override
        if not isinstance(articles, list):
            raise ValueError('Unexpected news-search response')
    except (requests.RequestException, ValueError, TypeError) as exc:
        code = getattr(getattr(exc, 'response', None), 'status_code', None)
        detail = f'HTTP {code}' if code is not None else type(exc).__name__
        audit.update(status='unavailable', note=f'GDELT search failed: {detail}.')
        return None, audit
    records = []
    for article in articles[:30]:
        if not isinstance(article, dict):
            continue
        url = article.get('url', '')
        host = (urlsplit(url).hostname or '').lower()
        item = {'title': str(article.get('title', ''))[:300], 'url': url,
                'seen_date': article.get('seendate'), 'result': 'not an accessible S&P action'}
        audit['candidates'].append(item)
        if not (host == 'spglobal.com' or host.endswith('.spglobal.com')) or '/ratings/' not in url or urlsplit(url).scheme != 'https':
            continue
        try:
            page = get(url, timeout=12, headers={'User-Agent': 'Mozilla/5.0 CreditEvidenceDesk/1.0'})
            page.raise_for_status()
            final_host = (urlsplit(page.url).hostname or '').lower()
            if not (final_host == 'spglobal.com' or final_host.endswith('.spglobal.com')):
                item['result'] = 'redirect outside agency domain'
                continue
            soup = BeautifulSoup(page.content, 'html.parser')
            script = soup.find('script', id='__NEXT_DATA__')
            if not script or not script.string:
                item['result'] = 'agency article metadata unavailable'
                continue
            payload = json.loads(script.string)
            dates = []
            def visit(v):
                if isinstance(v, dict):
                    if v.get('type') == 'date' and isinstance(v.get('text'), str):
                        dates.append(v['text'])
                    for child in v.values(): visit(child)
                elif isinstance(v, list):
                    for child in v: visit(child)
            visit(payload)
            if not dates:
                item['result'] = 'agency publication date unavailable'
                continue
            action_date = datetime.strptime(dates[0], '%d-%b-%Y').date()
            if action_date > cutoff:
                item['result'] = 'article after analysis date'
                continue
            text = _page_text(page.content)
            # A short issuer token must also match the SEC name. Ambiguous
            # multi-grade sentences are rejected unless they explicitly say "to".
            issuer_token = issuer_phrase
            if len(issuer_token) < 4:
                item['result'] = 'issuer name too short to match safely'
                continue
            sentences = re.split(r'(?<=[.!?])\s+', text)
            for index, sentence in enumerate(sentences):
                if (re.search(r'\bsame as our\b.{0,80}\bissuer\s+(?:credit\s+)?rating\s+on\s+the\s+company\b', sentence, re.I)
                        and not re.search(r'\b' + re.escape(issuer_token) + r'\b', sentence, re.I)
                        and index and len(sentences[index - 1]) < 400):
                    # Some agency actions name the company in the preceding
                    # sentence and then say that the issue matches its issuer rating.
                    previous = ' '.join(sentences[max(0, index - 2):index])
                    if len(previous) < 500 and re.search(r'\bissue.level rating\b', previous, re.I):
                        sentence = previous + ' ' + sentence
                if len(sentence) > 700 or not re.search(r'\b' + re.escape(issuer_token) + r'\b', sentence, re.I) or not re.search(r'\bissuer\s+(?:credit\s+)?rating\b', sentence, re.I):
                    continue
                grades = re.findall(r'(?<![\w])(?:AAA|AA[+-]?|A[+-]?|BBB[+-]?|BB[+-]?|B[+-]?|CCC[+-]?|CC|D)(?![\w+\-])', sentence)
                target = re.search(r'issuer\s+(?:credit\s+)?rating\b.{0,100}?\bto\s+[\'\u2018\u2019"]?((?:AAA|AA[+-]?|A[+-]?|BBB[+-]?|BB[+-]?|B[+-]?|CCC[+-]?|CC|D))(?![\w+\-])', sentence, re.I)
                adjacent = re.search(r'(?<![\w])((?:AAA|AA[+-]?|A[+-]?|BBB[+-]?|BB[+-]?|B[+-]?|CCC[+-]?|CC|D))[\'\u2018\u2019"\s]*(?:long[- ]term\s+)?issuer\s+(?:credit\s+)?rating', sentence)
                grade = target.group(1) if target else (adjacent.group(1) if adjacent else (grades[0] if len(set(grades)) == 1 else None))
                if not grade:
                    continue
                record = {'agency': 'S&P Global Ratings', 'issuer': issuer_token, 'cik': str(company['cik']),
                          'rating': grade, 'rating_date': action_date.isoformat(), 'scope': 'issuer',
                          'source': url, 'quote': sentence}
                checked = validate(record, company, cutoff, fetch=lambda *a, **k: page)
                if checked['status'] != 'unavailable':
                    checked['status'] = 'dated agency report; current status unconfirmed'
                    item['result'] = 'dated issuer rating evidence verified'
                    records.append(checked)
                    break
            else:
                item['result'] = 'issuer rating could not be extracted unambiguously'
        except (requests.RequestException, ValueError, TypeError, KeyError):
            item['result'] = 'agency page inaccessible or ambiguous'
    records.sort(key=lambda r: r['rating_date'], reverse=True)
    return (records[0] if records else None), audit


def discover_exa(company, cutoff, session=None, get=None):
    """Use Exa's public, keyless MCP search to find agency-page candidates."""
    session = session or requests.Session()
    endpoint = 'https://mcp.exa.ai/mcp'
    headers = {'Accept': 'application/json, text/event-stream', 'Content-Type': 'application/json'}
    audit = {'provider': 'Exa keyless MCP', 'status': 'unavailable', 'candidates': [],
             'note': 'Web search cannot guarantee that the latest agency action was found.'}
    def rpc(method, params, call_id):
        response = session.post(endpoint, headers=headers, json={'jsonrpc': '2.0', 'id': call_id,
                                'method': method, 'params': params}, timeout=25)
        response.raise_for_status()
        session_id = response.headers.get('Mcp-Session-Id')
        if session_id:
            headers['Mcp-Session-Id'] = session_id
        if 'text/event-stream' in response.headers.get('Content-Type', '') or response.text.lstrip().startswith('event:'):
            payload = '\n'.join(line[6:] for line in response.text.splitlines() if line.startswith('data: '))
            data = json.loads(payload)
        else:
            data = response.json()
        if data.get('error') or data.get('result', {}).get('isError'):
            raise ValueError('Search service returned an error')
        return data.get('result', {})
    try:
        rpc('initialize', {'protocolVersion': '2025-03-26', 'capabilities': {},
                           'clientInfo': {'name': 'credit-evidence-desk', 'version': '1.0'}}, 1)
        issuer = company['name']
        all_candidates = []
        queries = [f'{issuer} S&P Global Ratings issuer credit rating outlook rating action',
                   f'site:spratings.spglobal.com {issuer} issuer credit rating S&P Global Ratings']
        for index, query in enumerate(queries):
            result = rpc('tools/call', {'name': 'web_search_exa', 'arguments': {
                'query': query,
                'objective': f'Find dated official S&P Global Ratings issuer credit rating actions for {issuer} published on or before {cutoff}; exclude issue-only ratings.',
                'numResults': 15}}, 2 + index)
            content = '\n'.join(item.get('text', '') for item in result.get('content', []) if item.get('type') == 'text')
            urls = list(dict.fromkeys(re.findall(r'^URL:\s*(https://[^\s]+)', content, re.M)))[:20]
            articles = [{'url': url, 'title': 'Web search candidate'} for url in urls]
            found, checked = discover(company, cutoff, get=get, articles_override=articles)
            all_candidates.extend(checked['candidates'])
            if found:
                checked['provider'] = 'Exa keyless MCP'
                checked['candidates'] = all_candidates
                checked['note'] = audit['note']
                return found, checked
        return None, audit | {'status': 'searched', 'candidates': all_candidates}
    except (requests.RequestException, ValueError, TypeError, KeyError, StopIteration) as exc:
        code = getattr(getattr(exc, 'response', None), 'status_code', None)
        audit['note'] = f'Exa search failed: {"HTTP " + str(code) if code else type(exc).__name__}.'
        return None, audit


def _page_text(body):
    soup = BeautifulSoup(body, 'html.parser')
    texts = [soup.get_text(' ', strip=True)]
    script = soup.find('script', id='__NEXT_DATA__')
    if script and script.string:
        def walk(value):
            if isinstance(value, str):
                texts.append(value)
            elif isinstance(value, list):
                for item in value: walk(item)
            elif isinstance(value, dict):
                for item in value.values(): walk(item)
        try:
            walk(json.loads(script.string))
        except (ValueError, TypeError):
            pass
    return re.sub(r'\s+', ' ', ' '.join(texts)).strip()


def validate(record, company, cutoff, fetch=None):
    """Reject missing, future, issue-only or unsupported issuer actions.

    Exact source quotes and date must be on the agency's public page. This
    establishes dated evidence, never an agency's current surveillance status.
    """
    out = {'status': 'unavailable', 'reason': 'No verified issuer-rating action was supplied.'}
    if not isinstance(record, dict):
        return out
    needed = ('agency', 'issuer', 'cik', 'rating', 'rating_date', 'scope', 'source', 'quote')
    if not all(record.get(k) for k in needed):
        return out | {'reason': 'Required issuer, agency, date, rating, scope, source, CIK or quote is missing.'}
    agency = record['agency']
    hosts = {'S&P Global Ratings': ('spglobal.com',), "Moody's Ratings": ('moodys.com',)}
    host = (urlsplit(record['source']).hostname or '').lower()
    if agency not in hosts or not any(host == h or host.endswith('.' + h) for h in hosts[agency]) or urlsplit(record['source']).scheme != 'https':
        return out | {'reason': 'The source must be an HTTPS page on the named agency domain.'}
    if record['scope'] != 'issuer' or str(record['cik']).lstrip('0') != str(company['cik']).lstrip('0'):
        return out | {'reason': 'The proposed action is not an issuer rating for the selected CIK.'}
    if not re.search(r'\b' + re.escape(record['issuer']) + r'\b', company['name'], re.I):
        return out | {'reason': 'The issuer name does not match the SEC company name.'}
    try:
        action_date = date.fromisoformat(record['rating_date'])
        if action_date > date.fromisoformat(str(cutoff)):
            return out | {'reason': 'The rating action is after the analysis date.'}
        response = (fetch or requests.get)(record['source'], timeout=25, headers={'User-Agent': 'Mozilla/5.0 CreditEvidenceDesk/1.0'})
        response.raise_for_status()
        final_host = (urlsplit(response.url).hostname or '').lower()
        if not any(final_host == h or final_host.endswith('.' + h) for h in hosts[agency]):
            return out | {'reason': 'The page redirected outside the agency domain.'}
        text = _page_text(response.content)
    except (ValueError, TypeError, requests.RequestException, OSError) as exc:
        return out | {'reason': f'Agency evidence could not be accessed or checked: {type(exc).__name__}.'}
    quote = re.sub(r'\s+', ' ', record['quote']).strip()
    date_forms = (action_date.isoformat(), action_date.strftime('%d-%b-%Y'), action_date.strftime('%B %d, %Y'), action_date.strftime('%b %d, %Y'))
    if (quote not in text or not any(d.lower() in text.lower() for d in date_forms)
            or record['issuer'].lower() not in quote.lower()
            or not re.search(r'(?<![A-Za-z0-9])' + re.escape(record['rating']) + r'(?![A-Za-z0-9+\-])', quote, re.I)
            or not re.search(r'\bissuer\s+(?:credit\s+)?rating\b', quote, re.I)):
        return out | {'reason': 'The page did not establish the supplied date, issuer, rating and issuer-rating quote together.'}
    if record.get('outlook') and record['outlook'].lower() not in quote.lower():
        return out | {'reason': 'The supplied outlook is not supported by the quoted rating action.'}
    if record.get('rationale_quote') and re.sub(r'\s+', ' ', record['rationale_quote']).strip() not in text:
        return out | {'reason': 'The supplied agency rationale does not match the source page.'}
    if record.get('status', '').lower() == 'withdrawn' or re.search(r'\bwithdrawn\b', quote, re.I):
        state = 'withdrawn action; current status unconfirmed'
    elif (date.fromisoformat(str(cutoff)) - action_date).days > 365:
        state = 'stale dated action; current status unconfirmed'
    else:
        state = 'dated action; current status unconfirmed'
    return {**record, 'status': state, 'verified_quote': quote, 'source_text': text}


def read_record(path):
    if not path:
        return None
    return json.loads(Path(path).read_text(encoding='utf-8'))
