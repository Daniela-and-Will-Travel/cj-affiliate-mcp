"""Resolve CJ affiliate links without following tracking redirects."""

import re
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException

API = "https://link-search.api.cj.com/v2/link-search"
TRACKING_HOSTS = frozenset({
    "anrdoezrs.net", "awltovhc.com", "dpbolvw.net", "jdoqocy.com",
    "kqzyfj.com", "qksrv.net", "tkqlhce.com", "emjcd.com",
})
LINK_PATH = re.compile(r"/click-(\d+)-(\d+)(?:-\d+)?")
DECIMAL_ID = re.compile(r"[0-9]{1,20}")
PAGE_SIZE = 100
MAX_RESPONSE = 8 * 1024 * 1024


class CJError(Exception):
    """A safe error that does not contain credentials or the response body."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def strict_url(value):
    if not value or any(char.isspace() or ord(char) < 32 for char in value):
        return None
    try:
        link = urlsplit(value)
        if link.scheme == "https" and link.hostname and not link.username and not link.password and (
            link.port in {None, 443}
        ) and not re.search(r"[\\%]", link.netloc):
            return link
    except ValueError:
        pass
    return None


def host(url):
    return url.hostname.removeprefix("www.")


def same_page(left, right):
    return host(left) == host(right) and (left.path or "/") == (right.path or "/") and (
        parse_qsl(left.query, keep_blank_values=True) ==
        parse_qsl(right.query, keep_blank_values=True)
    ) and left.fragment == right.fragment


def merchant_name(name):
    return "".join(char.casefold() for char in name if char.isalnum())


@dataclass(frozen=True)
class Offer:
    advertiser_id: str
    advertiser_name: str
    default_url: str
    tracking_url: str
    joined: bool
    deep_link_allowed: bool


@dataclass(frozen=True)
class Resolution:
    status: str
    reason: str
    destination: str
    tracking_url: str | None = None
    method: str | None = None
    advertiser_id: str | None = None
    link_id: str | None = None


def parse_page(xml):
    try:
        root = ElementTree.fromstring(xml)
    except (ElementTree.ParseError, DefusedXmlException) as error:
        raise CJError("CJ returned an unreadable Link Search response.") from error

    def local_name(tag):
        return tag.rsplit("}", 1)[-1].casefold()

    links = next((node for node in root if local_name(node.tag) == "links"), None)
    if links is None:
        raise CJError("CJ did not return a Link Search result.")
    results = []
    for node in links:
        if local_name(node.tag) != "link":
            continue
        data = {local_name(child.tag): (child.text or "").strip() for child in node}
        results.append(Offer(
            data.get("advertiser-id", ""), data.get("advertiser-name", ""),
            data.get("destination", ""), data.get("clickurl", ""),
            data.get("relationship-status", "").casefold() == "joined",
            data.get("allow-deep-linking", "").casefold() == "true",
        ))
    try:
        total = int(links.attrib["total-matched"]) if "total-matched" in links.attrib else None
        if total is not None and total < 0:
            raise ValueError
    except ValueError as error:
        raise CJError("CJ returned an invalid Link Search result count.") from error
    return results, total


class LinkSearch:
    def __init__(self, token, timeout=15):
        if not token or not re.fullmatch(r"[\x21-\x7e]{1,4096}", token):
            raise CJError("Supply a valid CJ personal access token.")
        self._token = token
        self._timeout = timeout
        self._opener = build_opener(NoRedirect())

    def page(self, *, website_id, page_number, advertiser_id=None, link_id=None):
        params = {
            "website-id": website_id, "advertiser-ids": advertiser_id or "joined",
            "page-number": page_number, "records-per-page": PAGE_SIZE,
        }
        if link_id:
            params["link-id"] = link_id
        request = Request(f"{API}?{urlencode(params)}", headers={
            "Accept": "application/xml", "Authorization": f"Bearer {self._token}",
        })
        try:
            with self._opener.open(request, timeout=self._timeout) as response:
                body = response.read(MAX_RESPONSE + 1)
        except HTTPError as error:
            error.close()
            messages = {
                401: "CJ did not accept the personal access token.",
                403: "CJ denied access to the specified publisher property.",
                429: "CJ Link Search is rate-limited. Try again later.",
            }
            raise CJError(messages.get(error.code, f"CJ Link Search returned HTTP {error.code}.")) from None
        except (URLError, TimeoutError, OSError):
            raise CJError("Could not reach CJ Link Search over HTTPS.") from None
        if len(body) > MAX_RESPONSE:
            raise CJError("CJ Link Search returned an oversized response.")
        return parse_page(body)


def candidates_from_page(offers, desired, website_id, advertiser_id, advertiser_name, link_id):
    for offer in offers:
        if not offer.joined or not DECIMAL_ID.fullmatch(offer.advertiser_id):
            continue
        if advertiser_id and advertiser_id != offer.advertiser_id:
            continue
        if advertiser_name and merchant_name(offer.advertiser_name) != merchant_name(advertiser_name):
            continue
        tracking = strict_url(offer.tracking_url)
        if tracking is None or host(tracking) not in TRACKING_HOSTS or tracking.fragment:
            continue
        ids = LINK_PATH.fullmatch(tracking.path)
        if not ids or ids[1] != website_id or (link_id and ids[2] != link_id):
            continue
        query = parse_qsl(tracking.query, keep_blank_values=True)
        targets = [value for key, value in query if key.casefold() == "url"]
        if len(targets) > 1:
            continue
        current_url = targets[0] if targets else offer.default_url
        current = strict_url(current_url)
        # CJ can report a legacy HTTP landing page. Use its host for a
        # permitted new HTTPS deep link, and never reuse the HTTP landing URL.
        comparable = current or strict_url(re.sub(r"^http://", "https://", current_url, flags=re.I))
        if comparable is None or host(comparable) != host(desired):
            continue
        if current is not None and same_page(current, desired):
            yield (0, offer.advertiser_id, ids[2], offer.tracking_url, "existing")
            continue
        if not offer.deep_link_allowed or not all(key.casefold() in {"url", "sid", "sg"} for key, _ in query):
            continue
        query = [(key, value) for key, value in query if key.casefold() != "url"]
        query.append(("url", desired.geturl()))
        url = urlunsplit(tracking._replace(query=urlencode(query)))
        yield (1, offer.advertiser_id, ids[2], url, "deep_link")


def resolve(client, destination, website_id, *, advertiser_id=None, advertiser_name=None, link_id=None, max_pages=8):
    """Prefer an exact CJ-issued link, then a permitted same-host deep link."""
    desired = strict_url(destination)
    if desired is None:
        raise CJError("Use a canonical HTTPS merchant page without credentials or a custom port.")
    for label, value in [("website ID", website_id), ("advertiser ID", advertiser_id), ("link ID", link_id)]:
        if (label == "website ID" or value is not None) and not DECIMAL_ID.fullmatch(value or ""):
            raise CJError(f"Supply a numeric CJ {label}.")
    choices = set()
    complete = False
    for number in range(1, max_pages + 1):
        offers, total = client.page(website_id=website_id, page_number=number,
                                    advertiser_id=advertiser_id, link_id=link_id)
        choices.update(candidates_from_page(offers, desired, website_id, advertiser_id, advertiser_name, link_id))
        if not offers or (total is not None and number * PAGE_SIZE >= total) or (
            total is None and len(offers) < PAGE_SIZE
        ):
            complete = True
            break
    if not complete:
        return Resolution("portal_required", "Search limit reached. Retry with a CJ advertiser or link ID.", destination)
    if not choices:
        return Resolution("portal_required", "CJ returned no eligible tracking link for this exact destination. Check the signed-in Deep Link Generator.", destination)
    if len({choice[1] for choice in choices}) != 1:
        return Resolution("portal_required", "Several joined advertisers match this site. Specify the CJ advertiser or link ID.", destination)
    _, matched_advertiser, matched_link, url, method = min(choices)
    return Resolution("resolved", "Matched an active CJ Link Search result.", destination, url,
                      method, matched_advertiser, matched_link)
