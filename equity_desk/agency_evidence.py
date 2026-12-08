"""Validate a user-supplied dated issuer-rating action against a public agency page."""
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup


FITCH_API = 'https://api.fitchratings.com/'
FITCH_RATINGS_QUERY = '''query FitchIssuerRatings($slug: String!) {
  getEntity(slug: $slug) {
    name
    identifiers { type value }
    ratings {
      ratingChangeDate ratingEffectiveDate ratingActionDescription ratingCode
      ratingAlertCode ratingTypeDescription
    }
    ratingHistory {
      ratingActionDescription ratingCode ratingAlertCode ratingEffectiveDate
      ratingTypeDescription ratingLocalValue ratingLocalActionDescription
      correctionFlag ratingChangeDate
    }
  }
}'''


def _fitch_slug(source):
    parts = urlsplit(str(source))
    host = (parts.hostname or '').lower()
    match = re.fullmatch(r'/entity/([a-z0-9-]+-\d+)/?', parts.path, re.I)
    if (parts.scheme != 'https' or host not in {'fitchratings.com', 'www.fitchratings.com'}
            or not match or parts.query or parts.fragment):
        return None
    return match.group(1)


def _fitch_payload(source, fetch=None):
    slug = _fitch_slug(source)
    if not slug:
        raise ValueError('Not a Fitch Ratings issuer profile URL')
    response = (fetch or requests.post)(FITCH_API, json={
        'operationName': 'FitchIssuerRatings',
        'variables': {'slug': slug},
        'query': FITCH_RATINGS_QUERY,
    }, timeout=25, headers={
        'Origin': 'https://www.fitchratings.com',
        'Referer': str(source),
        'User-Agent': 'Mozilla/5.0 CreditEvidenceDesk/1.0',
    })
    response.raise_for_status()
    payload = response.json()
    entity = (payload.get('data') or {}).get('getEntity') if isinstance(payload, dict) else None
    if not isinstance(entity, dict):
        raise ValueError('Fitch did not return public entity data')
    return entity


def _fitch_normalize_name(value):
    name = re.sub(r'[^a-z0-9 ]', ' ', str(value or '').casefold())
    words = name.split()
    while words and words[-1].rstrip('.') in {
            'inc', 'incorporated', 'corp', 'corporation', 'company', 'co', 'ltd', 'limited', 'plc'}:
        words.pop()
    return ' '.join(words)


def _fitch_date(row):
    raw = row.get('ratingEffectiveDate') or row.get('ratingChangeDate')
    try:
        return datetime.fromisoformat(str(raw).replace('Z', '+00:00')).date()
    except (ValueError, TypeError):
        return None


def _fitch_outlook(row):
    code = str(row.get('ratingAlertCode') or '')
    match = re.fullmatch(r'RO:(Pos|Neg|Sta|Evo)', code, re.I)
    return ({'pos': 'Positive', 'neg': 'Negative', 'sta': 'Stable', 'evo': 'Evolving'}
            .get(match.group(1).casefold()) if match else None)


def _fitch_quote(row, action_date):
    rating = row.get('ratingCode') or row.get('ratingLocalValue')
    action = row.get('ratingActionDescription') or row.get('ratingLocalActionDescription') or 'Rating action'
    rating_type = row.get('ratingTypeDescription') or ''
    return f'{rating} | {action} | {action_date.isoformat()} | {rating_type}'


def _fitch_rows(entity, company, source, cutoff):
    identifiers = entity.get('identifiers') or []
    cik = next((str(item.get('value', '')).lstrip('0') or '0' for item in identifiers
                if isinstance(item, dict) and re.sub(r'[^a-z]', '', str(item.get('type', '')).casefold()) == 'cikcode'), None)
    expected_cik = str(company.get('cik', '')).lstrip('0') or '0'
    if not cik or cik != expected_cik:
        return [], 'Fitch profile CIK does not match the selected issuer.'
    issuer = str(entity.get('name') or '').strip()
    if not issuer or _fitch_normalize_name(issuer) != _fitch_normalize_name(company.get('name')):
        return [], 'Fitch profile company name does not match the selected issuer.'
    cutoff_date = date.fromisoformat(str(cutoff))
    rows = entity.get('ratingHistory') or entity.get('ratings') or []
    candidates = []
    for row in rows:
        if not isinstance(row, dict) or row.get('correctionFlag'):
            continue
        rating_type = str(row.get('ratingTypeDescription') or '')
        if 'issuer default rating' not in rating_type.casefold():
            continue
        action_date = _fitch_date(row)
        rating = str(row.get('ratingCode') or row.get('ratingLocalValue') or '').strip()
        if not action_date or action_date > cutoff_date or not rating:
            continue
        quote = _fitch_quote(row, action_date)
        record = {
            'agency': 'Fitch Ratings', 'issuer': issuer, 'cik': str(company['cik']),
            'rating': rating, 'rating_date': action_date.isoformat(), 'scope': 'issuer',
            'source': str(source), 'quote': quote,
            'rating_action': row.get('ratingActionDescription') or row.get('ratingLocalActionDescription'),
            'rating_type': rating_type,
        }
        outlook = _fitch_outlook(row)
        if outlook:
            record['outlook'] = outlook
        candidates.append(record)
    candidates.sort(key=lambda item: item['rating_date'], reverse=True)
    return candidates, None if candidates else 'No dated Fitch issuer default rating was available on or before the analysis date.'


def _validate_fitch_payload(record, company, cutoff, entity):
    out = {'status': 'unavailable', 'reason': 'No verified Fitch issuer-rating action was supplied.'}
    source = str(record.get('source') or '')
    if not _fitch_slug(source):
        return out | {'reason': 'The source must be an HTTPS Fitch Ratings issuer profile.'}
    if (str(record.get('scope', '')).casefold() != 'issuer'
            or str(record.get('cik', '')).lstrip('0') != str(company.get('cik', '')).lstrip('0')):
        return out | {'reason': 'The proposed action is not an issuer rating for the selected CIK.'}
    try:
        action_date = date.fromisoformat(str(record.get('rating_date')))
        cutoff_date = date.fromisoformat(str(cutoff))
    except (ValueError, TypeError):
        return out | {'reason': 'The Fitch rating date is missing or invalid.'}
    if action_date > cutoff_date:
        return out | {'reason': 'The Fitch rating action is after the analysis date.'}
    candidates, error = _fitch_rows(entity, company, source, cutoff_date)
    if error:
        return out | {'reason': error}
    match = next((item for item in candidates
                  if item['rating_date'] == action_date.isoformat()
                  and item['rating'].casefold() == str(record.get('rating', '')).casefold()), None)
    if not match:
        return out | {'reason': 'The Fitch profile did not support the supplied date and issuer rating together.'}
    if str(record.get('quote') or '') != match['quote']:
        return out | {'reason': 'The supplied Fitch rating details do not match the agency profile.'}
    if record.get('outlook') and record['outlook'] != match.get('outlook'):
        return out | {'reason': 'The supplied Fitch outlook is not supported by the agency profile.'}
    age = (cutoff_date - action_date).days
    state = 'stale dated action; current status unconfirmed' if age > 365 else 'dated action; current status unconfirmed'
    source_text = (f"Fitch Ratings entity: {match['issuer']} (CIK {match['cik']}).\n"
                   f"{match['quote']}\n"
                   + (f"Outlook: {match['outlook']}\n" if match.get('outlook') else ''))
    return {**match, 'status': state, 'verified_quote': match['quote'], 'source_text': source_text}


def _verify_fitch_profile(source, company, cutoff, fetch=None):
    audit_item = {'title': 'Fitch Ratings issuer profile', 'url': source, 'result': 'not verified'}
    try:
        entity = _fitch_payload(source, fetch)
        records, error = _fitch_rows(entity, company, source, cutoff)
        if error:
            audit_item['result'] = error
            return None, audit_item
        for record in records:
            checked = _validate_fitch_payload(record, company, cutoff, entity)
            if checked.get('status') != 'unavailable':
                checked['discovery_note'] = 'Issuer identity, CIK, rating type, grade and effective date matched Fitch’s public entity profile.'
                audit_item.update(result='dated Fitch issuer rating verified', rating=checked['rating'],
                                  rating_date=checked['rating_date'], rating_action=checked.get('rating_action'))
                return checked, audit_item
        audit_item['result'] = 'Fitch profile contained no verifiable issuer rating.'
    except (requests.RequestException, ValueError, TypeError, KeyError) as exc:
        code = getattr(getattr(exc, 'response', None), 'status_code', None)
        audit_item['result'] = f"Fitch profile could not be checked: {'HTTP ' + str(code) if code else type(exc).__name__}."
    return None, audit_item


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


def discover_exa(company, cutoff, session=None, get=None, fitch_fetch=None):
    """Use Exa to locate dated S&P and Fitch issuer evidence, then verify it at the agency."""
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
        sp_articles = []
        fitch_urls = []
        queries = [f'{issuer} S&P Global Ratings issuer credit rating outlook rating action',
                   f'site:spratings.spglobal.com {issuer} issuer credit rating S&P Global Ratings',
                   f'site:fitchratings.com/entity {issuer} Fitch Long Term Issuer Default Rating']
        for index, query in enumerate(queries):
            result = rpc('tools/call', {'name': 'web_search_exa', 'arguments': {
                'query': query,
                'objective': f'Find official dated issuer-rating evidence for {issuer} from S&P Global Ratings or Fitch Ratings, published on or before {cutoff}; exclude bond or issue-only ratings.',
                'numResults': 15}}, 2 + index)
            content = '\n'.join(item.get('text', '') for item in result.get('content', []) if item.get('type') == 'text')
            urls = list(dict.fromkeys(re.findall(r'^URL:\s*(https://[^\s]+)', content, re.M)))[:20]
            for url in urls:
                host = (urlsplit(url).hostname or '').lower()
                if host in {'fitchratings.com', 'www.fitchratings.com'} and _fitch_slug(url):
                    fitch_urls.append(url)
                elif host == 'spglobal.com' or host.endswith('.spglobal.com'):
                    sp_articles.append({'url': url, 'title': 'Web search candidate'})

        verified = []
        if sp_articles:
            found, checked = discover(company, cutoff, get=get, articles_override=sp_articles[:40])
            all_candidates.extend(checked.get('candidates', []))
            if found:
                verified.append(found)
        for url in list(dict.fromkeys(fitch_urls))[:8]:
            found, candidate = _verify_fitch_profile(url, company, cutoff, fetch=fitch_fetch)
            all_candidates.append(candidate)
            if found:
                verified.append(found)
        if verified:
            newest = max(verified, key=lambda item: item['rating_date'])
            audit['status'] = 'searched'
            audit['candidates'] = all_candidates
            audit['note'] += ' Official agency profiles or actions were checked; search coverage may still be incomplete.'
            return newest, audit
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
    if agency == 'Fitch Ratings':
        try:
            entity = _fitch_payload(record['source'], fetch=fetch)
        except (ValueError, TypeError, KeyError, requests.RequestException, OSError) as exc:
            return out | {'reason': f'Fitch evidence could not be accessed or checked: {type(exc).__name__}.'}
        return _validate_fitch_payload(record, company, cutoff, entity)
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
