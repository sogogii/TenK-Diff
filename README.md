# TenK-Diff

Do large year-over-year changes in a company's 10-K Risk Factors predict its
stock returns? A small replication of _Lazy Prices_ (Cohen, Malloy, Nguyen, 2020) built on the data pipeline from
[TenK-RAG](https://github.com/sogogii/TenK-RAG).

**Status:** work in progress.

## Plan

1. List every 10-K a company has filed since 2006 (when Item 1A became required)
2. Extract the Risk Factors section (Item 1A)
3. Score how much it changed from the previous year
4. Compute stock returns after each filing date (done)
5. Compare companies with large vs. small changes (done)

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

## Results: Do Changes Predict Returns?

Returns are measured from the first close **after** each filing date (so no
information is used before it was public) over 21, 63, and 252 trading days,
minus SPY over the same window. Prices are split- and dividend-adjusted daily
closes from Yahoo Finance (via yfinance), cached locally. A sanity check passes:
BAC's 10-K filed 2009-02-27 shows +88% over the next month, the post-crisis
bank rally.

Companies are ranked by Jaccard **within each filing year** and split into
thirds, so market-wide rewrites (2009) do not drive the result.

| Median excess return         | 1 month | 3 months | 12 months |
| ---------------------------- | ------- | -------- | --------- |
| Changers (lowest third)      | +0.4%   | +1.0%    | +4.5%     |
| Non-changers (highest third) | −0.1%   | −0.1%    | +3.1%     |
| **Non-changers − changers**  | −0.5    | −1.1     | **−1.5**  |

Spearman correlation between change rank and excess return is about 0 at all
horizons. A permutation test (labels shuffled within each year, 2,000 times)
gives **p = 0.65** for the 12-month gap.

**Conclusion: no detectable effect in this sample.** This is not evidence that
the effect does not exist. With about 120 filings per group and 12-month excess
returns that vary by tens of percent, the standard error of the gap is several
percentage points, larger than the effects reported in the literature. These
20 companies are also among the most closely followed stocks in the market,
where slow reaction to filings is least likely.

## Limitations and Next Steps

- **Sample size and survivorship.** 20 large companies that still exist today.
  A real test needs hundreds to thousands of companies, including delisted
  ones, which requires a different price source (e.g., CRSP).
- **Length.** Jaccard partly reflects length changes (Spearman −0.57); a
  regression should control for them.
- **Style vs. content.** Some changes are rewording (XOM 2010 switched to first
  person). Sentence embeddings could separate new content from rephrasing.
- **Other sections.** MD&A and legal proceedings may carry different signals.

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ../TenK-RAG    # reuses the TenK-RAG package
pip install jupyter
export SEC_USER_AGENT="Your Name your@email.com"
```
