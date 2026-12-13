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

## Data Coverage

Risk Factors sections were extracted from every original 10-K filed since 2006
by TenK-RAG's 20 companies (`python -m tenk_diff.extract`).

|                                                                                  | Filings       |
| -------------------------------------------------------------------------------- | ------------- |
| 10-Ks since 2006                                                                 | 409           |
| **Usable Risk Factors sections**                                                 | **388 (95%)** |
| No section in the document ("Not applicable" or a reference elsewhere: JNJ, UNH) | 14            |
| Not extracted (different heading scheme: CAT 2006–2010, NVDA 2006–2007)          | 7             |

GOOGL has only 11 filings: Alphabet became the parent company in 2015, and
earlier 10-Ks were filed under Google Inc.'s CIK.

**Extraction rules, and why**

- **Text:** line breaks only after block elements (p, div, br, tr). Newer
  filings split single words across inline spans ("RIS K FACTORS"), which broke
  matching when every tag was treated as a line break.
- **Headings:** "Item 1A ... Risk Factors" and "Item 1B ... Unresolved [SEC]
  Staff Comments" (or "Item 2 ... Properties" when there is no Item 1B), with
  any of `. : - – —` as separator, and only at the start of a line, so
  cross-references inside sentences never match.
- **Table of contents:** the longest span between a start and an end heading
  is the real section; TOC entries give spans of a few words.
- **Checks:** a section under 300 words is flagged. A relative cutoff (half the
  company's median) wrongly flagged early years, when many companies simply
  wrote shorter Risk Factors (e.g., BAC grew from 2,671 words in 2006 to
  16,573 in 2026).
- **Known noise:** a few sections end with a leftover page header (e.g., "THE
  GOLDMAN SACHS GROUP, INC. AND SUBSIDIARIES"). These repeat every year, so
  they barely affect year-over-year comparisons.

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

## Findings: 20 Companies, 368 Year-over-Year Comparisons

`python -m tenk_diff.measure` compares each usable section with the previous
year's (`data/processed/changes.csv`).

- **The two measures agree.** Spearman correlation between Jaccard and the
  new-sentence share is -0.85.
- **The biggest changes match real events:** JPM 2008 (financial crisis), BAC
  2009 (Merrill Lynch acquisition, government support), BAC 2011 (mortgage
  repurchase claims), PFE 2010 (Wyeth acquisition, health care reform), V 2016
  (Brexit), PFE 2021 (COVID-19 vaccine), NVDA 2022 (Russia–Ukraine, cyber
  threats).
- **Some changes are style, not content.** The largest single change (XOM
  2010, Jaccard 0.37) mostly reflects a switch to first person ("we", "us").
- **Length matters.** Jaccard correlates with the size of the length change
  (Spearman -0.57), so a backtest needs to control for it.
- **The year matters.** 2009 was a market-wide rewrite (median Jaccard 0.75 vs.
  about 0.90 in most years); 2021 was only mildly elevated. Companies should be
  compared with others in the same year, not across years.

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ../TenK-RAG    # reuses the TenK-RAG package
pip install jupyter
export SEC_USER_AGENT="Your Name your@email.com"
```
