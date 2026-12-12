"""Turn a 10-K document into clean text and extract the Risk Factors section."""

import re
import warnings

from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
from tenk_rag.parse import drop_page_furniture

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

# Line breaks go only after block elements; inline spans (which can split a
# word, e.g. "RIS" + "K FACTORS") are joined. Same idea as TenK-RAG's parser.
BLOCK_TAGS = ["p", "div", "br", "tr", "li", "table", "h1", "h2", "h3", "h4", "h5", "h6"]
CELL_TAGS = ["td", "th"]

# Headings must start a line, so cross-references inside sentences never match.
# Separators vary: "Item 1A." / "Item 1A:" / "Item 1A—"
SEP = r"\s*[.:\-–—]?\s*"
START = re.compile(rf"^\s*item\s*1a{SEP}risk\s*factors", re.IGNORECASE | re.MULTILINE)
# The section ends at Item 1B ("Unresolved [SEC] Staff Comments"), or at
# Item 2 ("Properties") in filings that have no Item 1B
END = re.compile(
    rf"^\s*item\s*(?:1b{SEP}unresolved|2{SEP}(?:description\s*of\s*)?propert)",
    re.IGNORECASE | re.MULTILINE,
)


def to_text(path):
    soup = BeautifulSoup(path.read_bytes(), "lxml")
    for tag in soup(["script", "style"]):
        tag.decompose()
    for tag in soup.find_all(BLOCK_TAGS):
        tag.append("\n")
    for tag in soup.find_all(CELL_TAGS):
        tag.append(" ")
    return soup.get_text()


def clean_text(path):
    # One line per text block, whitespace collapsed, page headers and footers removed
    lines = [" ".join(line.split()) for line in to_text(path).splitlines()]
    return "\n".join(drop_page_furniture([line for line in lines if line]))


def extract_risk_factors(text):
    """Longest span from an Item 1A heading to the next Item 1B heading.
    
    Table-of-contents entries also match, but there Item 1B follows right away,
    so the longest span is the real section.
    """
    best = None
    for start in START.finditer(text):
        end = END.search(text, start.end())
        if end is None:
            continue
        section = text[start.start():end.start()]
        if best is None or len(section) > len(best):
            best = section
    return best