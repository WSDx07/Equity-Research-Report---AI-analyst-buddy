"""Yahoo Finance failsafe for dated *basic* shares, never a diluted denominator."""
import json
from datetime import date, timedelta
from pathlib import Path


def read_yahoo_common_shares(run, ticker, as_of):
    end = date.fromisoformat(as_of)
    path = Path(run) / ('yahoo_basic_shares_' + as_of + '.json')
    if path.exists():
        data = json.loads(path.read_text(encoding='utf-8'))
        if data.get('ticker') == ticker and data.get('as_of') == as_of and data.get('source') == 'Yahoo Finance via yfinance':
            return data | {'file': path.name}
    try:
        import yfinance as yf
        series = yf.Ticker(ticker).get_shares_full(start=(end - timedelta(days=366)).isoformat(),
                                                   end=(end + timedelta(days=1)).isoformat())
        if series is None:
            return None
        candidates = []
        for stamp, raw in series.items():
            day = stamp.date()
            value = float(raw)
            if day <= end and value > 0 and value.is_integer():
                candidates.append((day, int(value)))
        if not candidates:
            return None
        day, value = max(candidates)
        data = {'source': 'Yahoo Finance via yfinance', 'ticker': ticker, 'as_of': as_of,
                'date': day.isoformat(), 'shares': value,
                'description': 'basic shares outstanding; unverified provider fallback; not diluted shares'}
        path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
        return data | {'file': path.name}
    except Exception as exc:
        print(f'Yahoo basic-share fallback unavailable ({type(exc).__name__}).', flush=True)
        return None
