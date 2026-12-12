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

## Early Findings: Apple, 2006–2026

Risk Factors (Item 1A) was extracted from all 21 Apple 10-Ks since 2006
(6,402 to 12,212 words; the section grew about 50% over 20 years) and each
filing was compared with the previous year.

| Measure                            | Range         | Useful?                                                 |
| ---------------------------------- | ------------- | ------------------------------------------------------- |
| Cosine similarity of word counts   | 0.989 – 1.000 | No: common words dominate, so every year looks the same |
| Jaccard similarity of vocabularies | 0.712 – 0.989 | Yes                                                     |
| Share of new sentences             | 10% – 88%     | Yes                                                     |

Jaccard and the new-sentence share agree on the most-changed years, and the
new words in those years match real events:

| Filing | Jaccard | New sentences | Top new words                                   | Event                           |
| ------ | ------- | ------------- | ----------------------------------------------- | ------------------------------- |
| 2007   | 0.712   | 88%           | mobile, iphone, carriers, cellular              | iPhone launch                   |
| 2011   | 0.765   | 57%           | pii, payment, card, earthquake, tsunami         | Data security; Japan earthquake |
| 2026   | 0.835   | 53%           | compute, infrastructure, models, agents, misuse | AI infrastructure               |

**Lessons from cleaning the text**

- Page footers ("Apple Inc. \| 2026 Form 10-K \| 19") change every year and
  were removed with TenK-RAG's `drop_page_furniture`.
- Removing them also removed table-of-contents page numbers, which broke the
  first rule for finding the real Item 1A heading. The final rule picks the
  longest span from an Item 1A heading to the next Item 1B heading.
- Quote style changed between filings (’ vs '), which made unchanged sentences
  look new until quotes were standardized.
- Older filings wrap lines mid-sentence, so sentences are split on punctuation
  only, never on line breaks.

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ../TenK-RAG    # reuses the TenK-RAG package
pip install jupyter
export SEC_USER_AGENT="Your Name your@email.com"
```
