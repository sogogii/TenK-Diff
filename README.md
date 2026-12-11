# TenK-Diff

Do large year-over-year changes in a company's 10-K Risk Factors predict its
stock returns? A small replication of _Lazy Prices_ (Cohen, Malloy, Nguyen, 2020) built on the data pipeline from
[TenK-RAG](https://github.com/sogogii/TenK-RAG).

**Status:** work in progress.

## Plan

1. List every 10-K a company has filed since 2006 (when Item 1A became required)
2. Extract the Risk Factors section (Item 1A)
3. Score how much it changed from the previous year
4. Compute stock returns after each filing date
5. Compare companies with large vs. small changes

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ../TenK-RAG    # reuses the TenK-RAG package
pip install jupyter
export SEC_USER_AGENT="Your Name your@email.com"
```
