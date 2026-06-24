"""Fetch a company website (homepage + a few key pages) into readable text.

Offline only. Guards: http/https scheme, best-effort SSRF block (loopback /
private / link-local literal IPs — note: DNS names are NOT resolved here, so
this is defense-in-depth, not a hard SSRF boundary), request timeout, capped
redirects, capped HTML size, capped page count, capped total text. Subpage
failures are skipped; only a failed homepage aborts the scrape.

Redirects are followed, and link discovery uses the homepage's *final* URL
(post-redirect), so a bare-domain → www (or http → https) redirect does not
silently zero out subpage discovery.
"""
from __future__ import annotations

import ipaddress
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlparse

import httpx

from app.config import settings
from app.scraper.extract import find_internal_links, html_to_text


class ScrapeError(Exception):
    """Raised when a site cannot be fetched at all (bad URL or dead homepage)."""


@dataclass
class ScrapeResult:
    text: str
    source_urls: list[str] = field(default_factory=list)


_ALLOWED_SCHEMES = {"http", "https"}
_BLOCKED_HOST_NAMES = {"localhost"}


def _is_blocked_host(host: str) -> bool:
    """Block obvious internal targets. Only catches literal IPs (no DNS lookup).

    Expects a bare hostname (urlparse strips the port and IPv6 brackets), e.g.
    "::1" not "[::1]:8000".
    """
    h = host.strip().lower()
    if h in _BLOCKED_HOST_NAMES:
        return True
    try:
        ip = ipaddress.ip_address(h)
    except ValueError:
        return False  # a hostname, not a literal IP — not resolved here
    return ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved


def _validate(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in _ALLOWED_SCHEMES:
        raise ScrapeError(f"Schema URL non consentito: {parsed.scheme or '(vuoto)'}")
    if not parsed.netloc:
        raise ScrapeError(f"URL senza host: {url}")
    if _is_blocked_host(parsed.hostname or ""):
        raise ScrapeError(f"Host non consentito (interno): {parsed.hostname}")


async def _get_html(client: httpx.AsyncClient, url: str) -> Optional[tuple[str, str]]:
    """Fetch one URL; return (final_url, html) or None (skip non-HTML / errors)."""
    try:
        resp = await client.get(url)
        resp.raise_for_status()
    except httpx.HTTPError:
        return None
    ctype = resp.headers.get("content-type", "").lower()
    if "html" not in ctype:
        return None
    return str(resp.url), resp.text[: settings.scrape_max_html_chars]


async def fetch_site(url: str) -> ScrapeResult:
    _validate(url)
    headers = {"User-Agent": settings.scrape_user_agent}
    async with httpx.AsyncClient(
        headers=headers,
        timeout=settings.scrape_timeout,
        follow_redirects=True,
        max_redirects=5,
    ) as client:
        home = await _get_html(client, url)
        if home is None:
            raise ScrapeError(f"Impossibile scaricare la home: {url}")
        home_url, home_html = home
        # Re-check the post-redirect host (defense-in-depth against a redirect
        # that lands on an internal address).
        _validate(home_url)
        pages: list[tuple[str, str]] = [(home_url, home_html)]

        links = find_internal_links(home_html, home_url, settings.scrape_link_keywords)
        for link in links[: settings.scrape_max_subpages]:
            got = await _get_html(client, link)
            if got:
                pages.append(got)

    texts = [t for _, html in pages if (t := html_to_text(html))]
    combined = "\n\n".join(texts)[: settings.scrape_max_chars]
    if not combined.strip():
        raise ScrapeError(f"Nessun testo estratto da {url}")
    return ScrapeResult(text=combined, source_urls=[u for u, _ in pages])
