"""Download every 10-K since 2006 and extract its Risk Factors section.

Usage: python -m tenk_diff.extract [TICKER ...]   (default: TenK-RAG's 20 companies)
"""

import json
import statistics
import sys

from tenk_rag.collect import CIK_OVERRIDES, TICKERS

from tenk_diff.config import MIN_WORDS, PROCESSED_DIR, SINCE
from tenk_diff.edgar import download, list_10ks, load_ciks
from tenk_diff.sections import clean_text, extract_risk_factors

MIN_WORDS = 300   # bad cuts are a few dozen words; real sections start in the hundreds


def process(ticker, cik):
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out = PROCESSED_DIR / f"{ticker}.json"
    # Reuse finished filings so and interrupted run can resume
    sections = json.loads(out.read_text()) if out.exists() else {}

    for filing in list_10ks(cik, since=SINCE):
        date = filing["filing_date"]
        if date in sections:
            continue
        path = download(cik, ticker, filing)
        sections[date] = extract_risk_factors(clean_text(path))
        out.write_text(json.dumps(sections, indent=2, ensure_ascii=False))
    return sections


def main():
    tickers = sys.argv[1:] or TICKERS
    ciks = load_ciks()
    for ticker in tickers:
        cik = CIK_OVERRIDES.get(ticker) or ciks[ticker]
        sections = process(ticker, cik)
        words = [len(s.split()) for s in sections.values() if s]
        missing = sum(s is None for s in sections.values())
        short = sum(n < MIN_WORDS for n in words)
        median = int(statistics.median(words)) if words else 0
        print(f"{ticker:<6} filings={len(sections):>3}  missing={missing:>3}  "
              f"short={short:>3}  median words={median:>7,}")


if __name__=="__main__":
    main()