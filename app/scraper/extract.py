"""HTML → readable text and same-site link discovery (BeautifulSoup)."""
from __future__ import annotations

import re
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

# Tags whose content is noise for a company description.
_DROP_TAGS = ("script", "style", "noscript", "svg", "template", "iframe", "head")
_WS_RE = re.compile(r"[ \t]+")


def html_to_text(html: str) -> str:
    """Strip markup and boilerplate tags, return whitespace-collapsed text."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(_DROP_TAGS):
        tag.decompose()
    text = soup.get_text(separator="\n")
    lines = [_WS_RE.sub(" ", ln).strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def find_internal_links(html: str, base_url: str, keywords: list[str]) -> list[str]:
    """Return same-site links whose path or anchor text matches a keyword.

    Used to follow a few high-signal pages (chi-siamo, prodotti, ...) beyond the
    homepage. Cross-domain, anchor, mailto/tel/js links are skipped.
    """
    soup = BeautifulSoup(html, "html.parser")
    base_host = urlparse(base_url).netloc
    found: list[str] = []
    seen: set[str] = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        absolute = urljoin(base_url, href).split("#")[0]
        parsed = urlparse(absolute)
        if parsed.scheme not in ("http", "https") or parsed.netloc != base_host:
            continue
        if absolute == base_url or absolute in seen:
            continue
        haystack = f"{parsed.path} {a.get_text() or ''}".lower()
        if any(k in haystack for k in keywords):
            seen.add(absolute)
            found.append(absolute)
    return found
