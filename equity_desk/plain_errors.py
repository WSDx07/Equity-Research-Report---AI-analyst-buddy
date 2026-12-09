"""Turn a raw desk error into a short message a non-technical reader can act on."""
from __future__ import annotations

import re

# (pattern in the raw text, what happened, what to do). The first match wins.
KNOWN = [
    (r"No 10-K or Form 10 registration found",
     "This company does not file a US annual report (10-K). Foreign companies often file a 20-F, which the desk does not read.",
     "Choose a company that files 10-K and 10-Q reports with the SEC."),
    (r"No 10-Q found",
     "The desk could not find a recent quarterly report (10-Q) for this company.",
     "Choose a company with a recent 10-Q, or try again after the company files one."),
    (r"No Item 2\.02 8-K found",
     "The desk could not find an earnings release (an 8-K with Item 2.02) for this company.",
     "Choose a company that has published quarterly results, or try again after its next earnings release."),
    (r"was not found in SEC company_tickers|Invalid ticker",
     "The SEC does not list this ticker.",
     "Check the spelling of the ticker and try again."),
    (r"PURDUE_API_KEY missing|API_KEY and PURDUE_API_KEY are missing|FINDATA_API_KEY is missing",
     "A required access key is missing from the desk's settings.",
     "Add the missing key to the .env file, then start the run again."),
    (r"\b(401|403)\b.*(Purdue|genai)|Unauthorized",
     "The AI model service refused the access key.",
     "Check that the key in the .env file is correct and active."),
    (r"ReadTimeout|ConnectTimeout|timed out",
     "The AI model took too long to answer, so the run stopped.",
     "Start the run again. If it happens again, the model service may be busy; wait a few minutes."),
    (r"ConnectionError|Name or service not known|Max retries exceeded|Could not download",
     "The desk lost its internet connection to a data source.",
     "Check the internet connection and start the run again."),
    (r"Too Many Requests|\b429\b",
     "A data source asked the desk to slow down.",
     "Wait a minute, then start the run again."),
    (r"Invalid JSON|trailing characters|validation error|json_invalid",
     "The AI model sent an answer the desk could not read.",
     "Start the run again. A new run usually gets a readable answer."),
    (r"Playwright|playwright install chromium",
     "The tool that draws the one-page report card is not installed. The written report may still be saved.",
     "Install it once with: python -m playwright install chromium. Then start the run again."),
    (r"A run is already in progress",
     "Another run is still going.",
     "Wait for it to finish, then start the new run."),
]


def explain(raw: str) -> str:
    """Return a plain message, what to do, and the raw text as technical details."""
    raw = (raw or "").strip()
    for pattern, what, todo in KNOWN:
        if re.search(pattern, raw, re.I):
            return f"{what}\nWhat to do: {todo}\n\nTechnical details: {raw}"
    return ("The run stopped because of an unexpected problem.\n"
            "What to do: Start the run again. If it stops again, send the technical details below to the team."
            f"\n\nTechnical details: {raw or 'none recorded'}")
