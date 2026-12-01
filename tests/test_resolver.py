import unittest
from dataclasses import replace
from urllib.parse import parse_qs, urlsplit

from cj_affiliate_mcp.resolver import CJError, LinkSearch, Offer, parse_page, resolve

PID = "987654"
TARGET = "https://www.booking.com/accommodation/city/is/reykjavik.html"
TRACKING = f"https://www.tkqlhce.com/click-{PID}-321"
BASE = Offer("432", "Booking.com", "https://www.booking.com/", TRACKING, True, True)


class FixtureSearch:
    def __init__(self, offers, total=None):
        self.offers = offers
        self.total = len(offers) if total is None else total
        self.calls = []

    def page(self, **query):
        self.calls.append(query)
        return self.offers, self.total


class ResolverTests(unittest.TestCase):
    def test_exact_unmodified_link_beats_eligible_deep_link(self):
        exact = replace(BASE, default_url=TARGET, tracking_url=TRACKING.replace("-321", "-322"),
                        deep_link_allowed=False)
        result = resolve(FixtureSearch([BASE, exact]), TARGET, PID)
        self.assertEqual((result.status, result.method), ("resolved", "existing"))
        self.assertEqual(result.tracking_url, exact.tracking_url)

    def test_permitted_deep_link_roundtrips_exact_destination_and_property(self):
        target = TARGET + "?ref=one%20two&empty=#listing"
        client = FixtureSearch([replace(BASE, tracking_url=TRACKING+"?sid=campaign")])
        result = resolve(client, target, PID, link_id="321")
        self.assertEqual(client.calls[0]["link_id"], "321")
        self.assertEqual((result.status, result.method), ("resolved", "deep_link"))
        self.assertEqual(parse_qs(urlsplit(result.tracking_url).query), {"sid": ["campaign"], "url": [target]})

    def test_legacy_http_default_only_used_to_match_an_eligible_https_link(self):
        legacy = replace(BASE, default_url=TARGET.replace("https://", "http://"))
        result = resolve(FixtureSearch([legacy]), TARGET, PID)
        self.assertEqual(result.method, "deep_link")
        self.assertEqual(parse_qs(urlsplit(result.tracking_url).query)["url"], [TARGET])
        blocked = resolve(FixtureSearch([replace(legacy, deep_link_allowed=False)]), TARGET, PID)
        self.assertEqual(blocked.status, "portal_required")

    def test_declined_and_mismatched_offers_require_portal(self):
        for offer in [
            replace(BASE, joined=False),
            replace(BASE, deep_link_allowed=False),
            replace(BASE, default_url="https://www.booking.com.example/"),
            replace(BASE, tracking_url=TRACKING.replace(PID, "123456")),
            replace(BASE, tracking_url=TRACKING.replace("tkqlhce.com", "example.org")),
            replace(BASE, tracking_url=TRACKING+"?cjsku=product-42"),
        ]:
            with self.subTest(offer=offer):
                result = resolve(FixtureSearch([offer]), TARGET, PID)
                self.assertEqual(result.status, "portal_required")
                self.assertIsNone(result.tracking_url)

    def test_ambiguous_and_incomplete_searches_return_no_tracking_link(self):
        ambiguous = resolve(FixtureSearch([BASE, replace(BASE, advertiser_id="433")]), TARGET, PID)
        self.assertIn("Several joined", ambiguous.reason)
        incomplete = resolve(FixtureSearch([BASE], total=1000), TARGET, PID, max_pages=1)
        self.assertIn("Search limit", incomplete.reason)
        self.assertIsNone(ambiguous.tracking_url)
        self.assertIsNone(incomplete.tracking_url)

    def test_uses_fixed_cj_endpoint_with_secret_only_in_header(self):
        client = LinkSearch("synthetic-token")
        class MockResponse:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, maximum):
                return b"<cj-api><links total-matched='0'/></cj-api>"
        class MockOpener:
            def open(self, request, timeout):
                self.request = request
                return MockResponse()
        client._opener = MockOpener()
        self.assertEqual(client.page(website_id=PID, page_number=1, link_id="321"), ([], 0))
        request = client._opener.request
        target = urlsplit(request.full_url)
        self.assertEqual((target.scheme, target.netloc), ("https", "link-search.api.cj.com"))
        self.assertNotIn("synthetic-token", request.full_url)
        self.assertEqual(request.get_header("Authorization"), "Bearer synthetic-token")
        self.assertEqual(parse_qs(target.query)["advertiser-ids"], ["joined"])

    def test_parses_cj_fields_and_rejects_external_entities(self):
        data, count = parse_page(
            f"""<cj-api><links total-matched="1"><link>
            <advertiser-id>432</advertiser-id><advertiser-name>Booking.com</advertiser-name>
            <destination>https://www.booking.com/</destination><clickUrl>{TRACKING}</clickUrl>
            <relationship-status>joined</relationship-status><allow-deep-linking>true</allow-deep-linking>
            </link></links></cj-api>""".encode()
        )
        self.assertEqual(data, [BASE])
        self.assertEqual(count, 1)
        with self.assertRaises(CJError):
            parse_page(b"<!DOCTYPE x [<!ENTITY secret SYSTEM 'file:///private'>]><x>&secret;</x>")
