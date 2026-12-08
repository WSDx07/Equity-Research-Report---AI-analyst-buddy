"""Fetch labeled Yahoo daily bars; these are not exchange-verified closes."""
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo
import math
import json
import subprocess
import sys
from pathlib import Path


def fetch_yahoo_bars(ticker, start, end):
    try:
        import yfinance as yf
    except ImportError:
        python = Path(__file__).resolve().parents[1] / '.venv' / 'Scripts' / 'python.exe'
        if not python.is_file() or Path(sys.executable).resolve() == python.resolve():
            raise
        code = 'import json,sys; from equity_desk.yahoo_bars import fetch_yahoo_bars; print(json.dumps(fetch_yahoo_bars(*sys.argv[1:])))'
        result = subprocess.run([str(python), '-c', code, ticker, str(start), str(end)],
                                cwd=str(Path(__file__).resolve().parents[1]), capture_output=True,
                                text=True, encoding='utf-8', timeout=90, check=True)
        return json.loads(result.stdout)
    first, last = date.fromisoformat(str(start)), date.fromisoformat(str(end))
    if last < first:
        raise ValueError('end date precedes start date')
    now = datetime.now(ZoneInfo('America/New_York'))
    frame = yf.Ticker(ticker).history(start=first.isoformat(), end=(last + timedelta(days=1)).isoformat(),
        interval='1d', auto_adjust=False, actions=False, prepost=False, rounding=True, timeout=15, raise_errors=True)
    bars = []
    for timestamp, row in frame.iterrows():
        day = timestamp.date()
        close, volume = float(row['Close']), float(row['Volume'])
        if (day < first or day > last or day > now.date() or (day == now.date() and now.time() < time(16))
                or not math.isfinite(close) or close <= 0 or not math.isfinite(volume) or volume < 0 or not volume.is_integer()):
            continue
        bars.append({'ticker': ticker.upper(), 'date': day.isoformat(), 'close': str(close),
                     'volume': str(int(volume)), 'basis': 'yahoo_close_fallback',
                     'session': 'regular', 'when_issued': False})
    if not bars:
        raise ValueError('Yahoo returned no valid daily bars')
    return sorted(bars, key=lambda bar: bar['date'])
