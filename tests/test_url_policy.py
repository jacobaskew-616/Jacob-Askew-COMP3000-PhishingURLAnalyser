"""Check address handling without visiting the example websites."""

import socket
import unittest
from unittest.mock import patch

from scripts.data.url_policy import describe_url, extractors


class URLPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.public, cls.private = extractors()

    def describe(self, url):
        return describe_url(url, self.public, self.private)

    def test_main_website_name(self):
        details, error = self.describe(
            "https://shop.example.co.uk/account"
        )

        self.assertIsNone(error)
        self.assertEqual(
            details["hostname"],
            "shop.example.co.uk",
        )
        self.assertEqual(
            details["registered_domain"],
            "example.co.uk",
        )

    def test_ip_addresses(self):
        examples = (
            ("http://192.0.2.1/login", "ip:192.0.2.1"),
            ("https://[2001:db8::1]/", "ip:2001:db8::1"),
        )

        for url, expected_group in examples:
            with self.subTest(url=url):
                details, error = self.describe(url)

                self.assertIsNone(error)
                self.assertEqual(details["host_type"], "ip")
                self.assertEqual(
                    details["domain_group"],
                    expected_group,
                )

    def test_international_website_name(self):
        first, first_error = self.describe(
            "https://b\u00fccher.de/page"
        )
        second, second_error = self.describe(
            "https://xn--bcher-kva.de/page"
        )

        self.assertIsNone(first_error)
        self.assertIsNone(second_error)
        self.assertEqual(
            first["hostname"],
            second["hostname"],
        )
        self.assertEqual(
            first["domain_group"],
            second["domain_group"],
        )

    def test_shared_storage_address_is_kept(self):
        details, error = self.describe(
            "https://s3.amazonaws.com/example-bucket/login"
        )

        self.assertIsNone(error)
        self.assertEqual(
            details["domain_group"],
            "domain:amazonaws.com",
        )
        self.assertIn("bare_private_suffix", details["flags"])

    def test_sites_on_same_hosting_provider_stay_together(self):
        first, first_error = self.describe(
            "https://tenant-one.firebaseapp.com/"
        )
        second, second_error = self.describe(
            "https://tenant-two.firebaseapp.com/"
        )

        self.assertIsNone(first_error)
        self.assertIsNone(second_error)
        self.assertEqual(
            first["domain_group"],
            second["domain_group"],
        )

    def test_unrecognised_ending_is_kept(self):
        details, error = self.describe(
            "https://example.invalid/path"
        )

        self.assertIsNone(error)
        self.assertEqual(
            details["domain_group"],
            "host:example.invalid",
        )
        self.assertIn(
            "hostname_fallback_group",
            details["flags"],
        )

    def test_address_contents_are_preserved(self):
        url = "https://user:Pass@EXAMPLE.org:443/Aa?token=AbC#section"

        details, error = self.describe(url)

        self.assertIsNone(error)
        self.assertEqual(details["url"], url)
        self.assertEqual(details["hostname"], "example.org")
        self.assertIn("userinfo_present", details["flags"])
        self.assertIn("fragment_present", details["flags"])

    def test_unsupported_input_has_a_reason(self):
        examples = (
            (
                "",
                "blank_or_whitespace_or_control_character",
            ),
            (
                "https://example.org/a b",
                "blank_or_whitespace_or_control_character",
            ),
            (
                "ftp://example.org/",
                "unsupported_scheme",
            ),
            (
                "https:///account",
                "missing_hostname",
            ),
            (
                "https://example.org:99999/",
                "parser_or_port_error",
            ),
        )

        for url, expected_error in examples:
            with self.subTest(url=url):
                details, error = self.describe(url)

                self.assertIsNone(details)
                self.assertEqual(error, expected_error)

    def test_name_conversion_failure_is_flagged(self):
        details, error = self.describe(
            "https://cs--example.firebaseapp.com/"
        )

        self.assertIsNone(error)
        self.assertIn(
            "idna_normalisation_unavailable",
            details["flags"],
        )

    def test_outer_spaces_are_trimmed_and_recorded(self):
        details, error = self.describe(
            "  https://example.org/  "
        )

        self.assertIsNone(error)
        self.assertEqual(details["url"], "https://example.org/")
        self.assertIn("outer_whitespace", details["flags"])

    def test_network_connection_is_not_needed(self):
        with patch.object(
            socket.socket,
            "connect",
            side_effect=AssertionError(
                "Network connection attempted"
            ),
        ):
            public, private = extractors()

            details, error = describe_url(
                "https://example.org/",
                public,
                private,
            )

        self.assertIsNone(error)
        self.assertEqual(
            details["registered_domain"],
            "example.org",
        )


if __name__ == "__main__":
    unittest.main()