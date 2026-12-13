"""Year-over-year change in Risk Factors for every company.

Usage: python -m tenk_diff.measure
Writes data/processed/changes.csv with one row per filing compared with the previous one.
Paris where either year has no section are skipped.
"""

import csv
import json

from tenk_diff.config import MIN_WORDS, PROCESSED_DIR
from tenk_diff.similarity import jaccard, new_sentence_share

OUT = PROCESSED_DIR / "changes.csv"
FIELDS = ["ticker", "filing_date", "prev_filing_date", "words", "prev_words",
          "jaccard", "new_share"]


def usable(section):
    """A real Risk Factors section, not missing and not a stub."""
    return section is not None and len(section.split()) >= MIN_WORDS


def main():
    rows = []
    for path in sorted(PROCESSED_DIR.glob("*.json")):
        if "_" in path.stem:   # skip notebook outputs such as AAPL_risk_factors.json
            continue
        sections = json.loads(path.read_text())
        dates = sorted(sections)

        for prev_date, date in zip(dates, dates[1:]):
            prev, curr = sections[prev_date], sections[date]
            if not (usable(prev) and usable(curr)):
                continue   # need a real section in both years
            rows.append({
                "ticker": path.stem,
                "filing_date": date,
                "prev_filing_date": prev_date,
                "words": len(curr.split()),
                "prev_words": len(prev.split()),
                "jaccard": round(jaccard(prev, curr), 4),
                "new_share": round(new_sentence_share(prev, curr), 4),
            })

    with OUT.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    companies = len({r["ticker"] for r in rows})
    print(f"{len(rows)} year-over-year comparisons for {companies} companies -> {OUT}")


if __name__=="__main__":
    main()