"""One bounded company-news search, with saved evidence preferred. No models."""
import json
import re
from datetime import timedelta, datetime, timezone
from urllib.parse import urlsplit
import requests
from bs4 import BeautifulSoup
from equity_desk.news_research import _rpc


def collect_news(run, folder, *, offline=False):
    cache = folder / 'company_news.json'
    audit = {'policy': 'Saved first; at most one company search and three page attempts; no retries', 'attempts': []}
    if cache.exists():
        saved = json.loads(cache.read_text(encoding='utf-8'))
        if saved.get('ticker') != run.ticker:
            return [], dict(audit, error='Saved news ticker mismatch')
        return [x for x in saved.get('items', []) if str(run.as_of-timedelta(days=90)) <= x.get('date', '') <= str(run.as_of)], dict(audit, saved_record=str(cache.name), retrieval=saved.get('retrieved_at'))
    macro = run.read_json('macro_news_evidence.json') or {}
    items = []
    if macro.get('company', {}).get('ticker') == run.ticker:
        for x in macro.get('evidence', {}).values():
            if x.get('kind') == 'company news' and str(run.as_of-timedelta(days=90)) <= x.get('date', '') <= str(run.as_of):
                items.append(dict(x, ticker=run.ticker, source_url=x.get('url'), summary=x.get('text', '')[:220], publisher=urlsplit(x.get('url', '')).hostname))
    if offline or len(items) >= 3:
        return items, dict(audit, offline=offline)
    name = re.sub(r'\s+(?:CORP|CORPORATION|INC|INCORPORATED)\.?$', '', run.name, flags=re.I).strip()
    session = requests.Session()
    headers = {'Accept': 'application/json, text/event-stream', 'Content-Type': 'application/json'}
    try:
        _rpc(session, headers, 'initialize', {'protocolVersion': '2025-03-26', 'capabilities': {}, 'clientInfo': {'name': 'option2-news', 'version': '1'}}, 1)
        result = _rpc(session, headers, 'tools/call', {'name': 'web_search_exa', 'arguments': {'query': f'{name} company announcements earnings partnerships litigation {run.as_of-timedelta(days=90)} to {run.as_of}', 'numResults': 6}}, 2)
        text = '\n'.join(x.get('text', '') for x in result.get('content', []))
        urls = list(dict.fromkeys(re.findall(r'^URL:\s*(https://\S+)', text, re.M)))
        official = urlsplit(run.company.get('website', '')).hostname or ''
        blocked = set()
        for url in urls[:6]:
            host = urlsplit(url).hostname or ''
            trusted = any(host == h or host.endswith('.'+h) for h in ['reuters.com', 'wsj.com', 'washingtonpost.com']) or (official and (host == official or host.endswith('.'+official.removeprefix('www.'))))
            if not trusted or host in blocked or len(audit['attempts']) >= 3 or len(items) >= 3:
                continue
            entry = {'url': url}; audit['attempts'].append(entry)
            page = session.get(url, timeout=10)
            if page.status_code != 200:
                blocked.add(host); entry['status'] = page.status_code; continue
            soup = BeautifulSoup(page.content, 'html.parser')
            published = soup.find('meta', attrs={'property': 'article:published_time'})
            day = str(published.get('content', ''))[:10] if published else ''
            body = ' '.join(p.get_text(' ', strip=True) for p in soup.select('article p'))
            title = soup.h1.get_text(' ', strip=True) if soup.h1 else ''
            if not str(run.as_of-timedelta(days=90)) <= day <= str(run.as_of) or name.lower() not in body.lower() or len(body) < 200 or re.search(r'if you invested|stock tips|stocks to buy|sponsored', title, re.I):
                entry['status'] = 'Rejected: date, issuer, content or promotional filter'; continue
            items.append({'ticker': run.ticker, 'date': day, 'title': title, 'publisher': host, 'source_url': page.url, 'summary': body.split('. ')[0][:240]+'.', 'label': 'Company announcement' if official and host.endswith(official.removeprefix('www.')) else 'Publisher report'})
            entry['status'] = 'Opened and dated; not independently verified'
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        audit['error'] = type(exc).__name__
    cache.write_text(json.dumps({'ticker': run.ticker, 'retrieved_at': datetime.now(timezone.utc).isoformat(), 'items': items, 'audit': audit}, indent=2), encoding='utf-8')
    return items, audit
