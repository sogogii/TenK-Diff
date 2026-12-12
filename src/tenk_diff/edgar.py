"""Small SEC EDGAR client: list a company's 10-Ks and download them."""

import os
import time

import requests

from tenk_diff.config import RAW_DIR

SUBMISSIONS = "https://data.sec.gov/submissions/"


def get(url):
    agent = os.environ.get("SEC_USER_AGENT")
    if not agent:
        raise RuntimeError('Set SEC_USER_AGENT, e.g. "Your Name you@email.com"')
    time.sleep(0.2)   # stay under SEC's 10 requests per second
    response = requests.get(url, headers={"User-Agent": agent}, timeout=60)
    response.raise_for_status()
    return response


def load_ciks():
    """Map each ticker to its CIK."""
    data = get("https://www.sec.gov/files/company_tickers.json").json()
    return {row["ticker"]: row["cik_str"] for row in data.values()}


def list_10ks(cik, since=""):
    """Every original 10-K filed on or after `since`, oldest first."""
    data = get(f"{SUBMISSIONS}CIK{cik:010d}.json").json()
    # Recent filings come inline; older ones are split into extra files
    batches = [data["filings"]["recent"]]
    for extra in data["filings"].get("files", []):
        batches.append(get(SUBMISSIONS + extra["name"]).json())

    filings = []
    for batch in batches:
        for i, form in enumerate(batch["form"]):
            if form == "10-K" and batch["filingDate"][i] >= since:
                filings.append({
                    "filing_date": batch["filingDate"][i],
                    "report_date": batch["reportDate"][i],
                    "accession": batch["accessionNumber"][i],
                    "document": batch["primaryDocument"][i],
                })
    return sorted(filings, key=lambda f: f["filing_date"])


def download(cik, ticker, filing):
    """Save a filing's main document once and return its path."""
    folder = RAW_DIR / ticker
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{filing['filing_date']}.htm"

    if not path.exists():
        accession = filing["accession"].replace("-", "")
        url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{filing['document']}"
        path.write_bytes(get(url).content)
        
    return path
