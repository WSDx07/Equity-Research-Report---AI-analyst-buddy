"""Bounded, audited news search with dated, opened-source evidence."""
import json
import re
from datetime import date, timedelta
from urllib.parse import urlsplit
import requests
from bs4 import BeautifulSoup


def _rpc(session, headers, method, params, ident):
    response=session.post('https://mcp.exa.ai/mcp', headers=headers,
        json={'jsonrpc':'2.0','id':ident,'method':method,'params':params}, timeout=18)
    response.raise_for_status()
    sid=response.headers.get('Mcp-Session-Id')
    if sid: headers['Mcp-Session-Id']=sid
    if 'text/event-stream' in response.headers.get('Content-Type','') or response.text.lstrip().startswith('event:'):
        lines=[line[6:] for line in response.text.splitlines() if line.startswith('data: ')]
        payload=json.loads('\n'.join(lines))
    else: payload=response.json()
    if payload.get('error') or payload.get('result',{}).get('isError'): raise ValueError('search service error')
    return payload.get('result',{})


def search(company, industry, cutoff, get=requests.get, session=None):
    """Find candidates across two time windows; only opened, dated pages become evidence."""
    cutoff=date.fromisoformat(str(cutoff)); audit=[]; evidence={}; gaps=[]
    if cutoff != date.today():
        return evidence, audit, ['Historical independent news unavailable: archived page versions and later edits were not verified.']
    name=re.sub(r'[^A-Za-z0-9 &.-]', '', company.get('name','')).strip()
    name=re.sub(r'\s+(?:INC|INCORPORATED|CORP|CORPORATION|CO|COMPANY|PLC|LTD)\.?$', '', name, flags=re.I).strip()
    industry=re.sub(r'[^A-Za-z0-9 &.,/-]', '', industry or '').strip()[:120]
    if len(name)<4: return evidence, audit, ['Company name too short for a reliable news search.']
    queries=[]
    for label, query in [('company',f'"{name}" earnings results strategy acquisitions litigation debt'),
                         ('industry',f'"{industry}" industry competition regulation demand supply') if industry else ('industry',''),
                         ('macro','US economy inflation interest rates employment credit markets Federal Reserve')]:
        if not query:
            gaps.append('Industry news unavailable: SEC industry description is missing.')
            continue
        for period, start, end in [('recent',cutoff-timedelta(days=90),cutoff),
                                   ('older',cutoff-timedelta(days=730),cutoff-timedelta(days=91))]:
            queries.append((label,period,start,end,query))
    session=session or requests.Session()
    headers={'Accept':'application/json, text/event-stream','Content-Type':'application/json'}
    try:
        _rpc(session,headers,'initialize',{'protocolVersion':'2025-03-26','capabilities':{},'clientInfo':{'name':'macro-news-research','version':'1.0'}},1)
    except (requests.RequestException,ValueError,TypeError,KeyError) as exc:
        return evidence,audit,gaps+[f'News discovery unavailable ({type(exc).__name__}).']
    seen=set()
    for index,(category,period,start,end,query) in enumerate(queries,2):
        search_entry={'category':category,'period':period,'start':str(start),'end':str(end),'status':'searched','candidates':[]}
        audit.append(search_entry)
        try:
            result=_rpc(session,headers,'tools/call',{'name':'web_search_exa','arguments':{
                'query':query+' '+str(start)+' to '+str(end),
                'objective':f'Find substantive {category} reporting published between {start} and {end}; include contrasting developments.', 'numResults':8}},index)
            content='\n'.join(x.get('text','') for x in result.get('content',[]) if x.get('type')=='text')
            urls=list(dict.fromkeys(re.findall(r'^URL:\s*(https://\S+)',content,re.M)))[:6]
        except (requests.RequestException,ValueError,TypeError,KeyError) as exc:
            search_entry['status']='unavailable'; search_entry['error']=type(exc).__name__; continue
        for url in urls:
            item={'url':url,'status':'not reviewed'}; search_entry['candidates'].append(item)
            if url in seen: item['status']='duplicate'; continue
            seen.add(url)
            try:
                parsed=urlsplit(url)
                if parsed.scheme!='https' or not parsed.hostname: raise ValueError('invalid URL')
                page=get(url,timeout=8,headers={'User-Agent':'ResearchEvidenceDesk/1.0'})
                page.raise_for_status(); soup=BeautifulSoup(page.content,'html.parser')
                published=(soup.find('meta',attrs={'property':'article:published_time'}) or soup.find('meta',attrs={'name':'date'}) or soup.find('meta',attrs={'name':'pubdate'}))
                if not published: raise ValueError('publication date unavailable')
                published_day=date.fromisoformat(str(published.get('content',''))[:10])
                if not start<=published_day<=end: raise ValueError('publication date outside window')
                body=' '.join(p.get_text(' ',strip=True) for p in soup.find_all('p'))[:5000]
                if len(body)<200: raise ValueError('article text unavailable')
                if category=='company' and name.casefold() not in body.casefold(): raise ValueError('company name not in article')
                title=soup.title.get_text(' ',strip=True)[:250] if soup.title else 'News article'
                ident=f'{category}_news_{len(evidence)+1}'
                evidence[ident]={'kind':category+' news','date':str(published_day),'title':title,'url':page.url,'text':body,'window':period}
                item['status']='opened and dated'; item['evidence_id']=ident
                if sum(1 for x in evidence.values() if x['kind']==category+' news' and x['window']==period)>=3: break
            except (requests.RequestException,ValueError,TypeError,AttributeError) as exc:
                item['status']='unavailable or rejected'; item['reason']=str(exc)[:120]
        if not any(x.get('status')=='opened and dated' for x in search_entry['candidates']):
            gaps.append(f'No accessible {period} {category} articles passed source and date checks.')
    gaps.append('News discovery is a bounded sample, not a complete review; publication dates and issuer matching do not verify article claims.')
    return evidence,audit,gaps
