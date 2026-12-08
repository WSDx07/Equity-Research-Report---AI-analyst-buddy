"""Obtain worksheet bars: verified LSEG first, Yahoo Finance as a failsafe."""
from __future__ import annotations

import json
import math
import os
import subprocess
import tempfile
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo


def get_bars(root: Path, ticker: str, cik: str, as_of: str, *, lseg_evidence: str | None = None) -> Path | None:
    """Save a price file outside the repository; return None if neither source works."""
    end = date.fromisoformat(as_of)
    start = end - timedelta(days=120)
    output_dir = Path(tempfile.mkdtemp(prefix='desk-price-'))
    output = output_dir / 'bars.json'
    evidence = lseg_evidence or os.environ.get('LSEG_LISTING_EVIDENCE')
    if evidence:
        python = Path.home() / '.codex' / 'venvs' / 'us-spinoff-lseg' / 'Scripts' / 'python.exe'
        reader = root / '.agents/skills/us-spinoff-worksheet/scripts/read_workspace_bars.py'
        try:
            result = subprocess.run([str(python), str(reader), '--env', str(root / '.env'),
                                     '--evidence', str(evidence), '--start', start.isoformat(),
                                     '--end', end.isoformat(), '--output', str(output)],
                                    capture_output=True, text=True, timeout=90)
            if result.returncode == 0 and output.exists():
                data = json.loads(output.read_text(encoding='utf-8'))
                if (str(data.get('ticker', '')).upper() == ticker.upper()
                        and str(data.get('cik', '')).zfill(10) == str(cik).zfill(10)
                        and data.get('basis') == 'official_unadjusted' and data.get('bars')):
                    print('Price source: verified LSEG official closes.', flush=True)
                    return output
            print('LSEG official-close reader unavailable or returned no matching data; trying Yahoo Finance.', flush=True)
        except (OSError, subprocess.TimeoutExpired, ValueError):
            print('LSEG official-close reader failed; trying Yahoo Finance.', flush=True)
    else:
        print('LSEG listing and exchange evidence not configured; trying Yahoo Finance fallback.', flush=True)
    try:
        import yfinance as yf
        frame = yf.Ticker(ticker).history(start=start.isoformat(), end=(end + timedelta(days=1)).isoformat(),
                                          interval='1d', auto_adjust=False, actions=False, prepost=False,
                                          rounding=True, timeout=15, raise_errors=True)
        rows = []
        now = datetime.now(ZoneInfo('America/New_York'))
        for timestamp, row in frame.iterrows():
            day = timestamp.date()
            close, volume = float(row['Close']), float(row['Volume'])
            if (day > end or day > now.date() or (day == now.date() and now.time() < time(16))
                    or not math.isfinite(close) or close <= 0 or not math.isfinite(volume) or volume < 0 or not volume.is_integer()):
                continue
            rows.append({'ticker': ticker.upper(), 'date': day.isoformat(), 'close': str(close),
                         'volume': str(int(volume)), 'basis': 'yahoo_close_fallback',
                         'session': 'regular', 'when_issued': False})
        if not rows:
            raise ValueError('Yahoo returned no valid daily bars')
        output.write_text(json.dumps({'ticker': ticker.upper(), 'cik': str(cik).zfill(10),
            'basis': 'yahoo_close_fallback', 'session': 'regular', 'when_issued': False,
            'source': 'Yahoo Finance via yfinance; auto_adjust=False; not exchange-verified; historical values may reflect splits',
            'bars': rows}, indent=2) + '\n', encoding='utf-8')
        print('Price source: Yahoo Finance fallback; not exchange-verified.', flush=True)
        return output
    except Exception as exc:
        print(f'Yahoo Finance fallback unavailable ({type(exc).__name__}); price remains not computed.', flush=True)
        return None
