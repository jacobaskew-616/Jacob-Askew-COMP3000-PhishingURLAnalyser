"""Check the measurements calculated from website addresses."""

import socket
import unittest
from unittest.mock import patch

from scripts.data.url_features import (
    FEATURE_NAMES,
    MAX_URL_CHARACTERS,
    measure_url,
)
from scripts.data.url_policy import extractors


class URLFeatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.public, cls.private = extractors()

    def measure(self, url):
        return measure_url(url, self.public, self.private)

    def test_expected_measurements(self):
        result, error = self.measure(
            "https://a.b.example.co.uk:8443/A%20B?x=1&y=2#part"
        )

        self.assertIsNone(error)
        self.assertEqual(
            result["details"]["registered_domain"],
            "example.co.uk",
        )

        expected = {
            "url_length": 49,
            "hostname_length": 17,
            "path_length": 6,
            "query_length": 7,
            "subdomain_count": 2,
            "hostname_hyphen_count": 0,
            "hostname_digit_count": 0,
            "query_parameter_count": 2,
            "is_https": 1,
            "host_is_ip": 0,
            "has_userinfo": 0,
            "has_punycode_label": 0,
            "has_non_default_port": 1,
            "percent_escape_count": 1,
        }

        self.assertEqual(result["measurements"], expected)
        self.assertEqual(
            tuple(result["measurements"]),
            FEATURE_NAMES,
        )
        self.assertTrue(
            all(
                type(value) is int
                for value in result["measurements"].values()
            )
        )

    def test_ip_address_and_embedded_user_information(self):
        result, error = self.measure(
            "https://example.org@192.0.2.1:8080/login"
        )

        self.assertIsNone(error)
        self.assertEqual(
            result["details"]["hostname"],
            "192.0.2.1",
        )

        measurements = result["measurements"]

        self.assertEqual(measurements["host_is_ip"], 1)
        self.assertEqual(measurements["has_userinfo"], 1)
        self.assertEqual(
            measurements["has_non_default_port"],
            1,
        )
        self.assertEqual(measurements["subdomain_count"], 0)

    def test_ipv6_and_default_ports(self):
        examples = (
            "https://[2001:db8::1]:443/a",
            "http://[2001:db8::1]:80/a",
        )

        for url in examples:
            with self.subTest(url=url):
                result, error = self.measure(url)

                self.assertIsNone(error)

                measurements = result["measurements"]

                self.assertEqual(
                    measurements["host_is_ip"],
                    1,
                )
                self.assertEqual(
                    measurements["subdomain_count"],
                    0,
                )
                self.assertEqual(
                    measurements["has_non_default_port"],
                    0,
                )

    def test_empty_query_items_and_encoded_characters(self):
        result, error = self.measure(
            "https://example.org/%2f%ZZ?x=%20&&y=%25&#part%20"
        )

        self.assertIsNone(error)
        self.assertEqual(
            result["measurements"]["query_parameter_count"],
            2,
        )
        self.assertEqual(
            result["measurements"]["percent_escape_count"],
            3,
        )

    def test_international_name_measurements(self):
        first, first_error = self.measure(
            "https://b\u00fccher.de/page"
        )
        second, second_error = self.measure(
            "https://xn--bcher-kva.de/page"
        )

        self.assertIsNone(first_error)
        self.assertIsNone(second_error)
        self.assertEqual(
            first["measurements"]["hostname_length"],
            second["measurements"]["hostname_length"],
        )
        self.assertEqual(
            first["measurements"]["has_punycode_label"],
            1,
        )
        self.assertEqual(
            second["measurements"]["has_punycode_label"],
            1,
        )

    def test_unsupported_input_returns_a_reason(self):
        examples = (
            (
                None,
                "text_required",
            ),
            (
                "",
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
                "https://example.org/a b",
                "blank_or_whitespace_or_control_character",
            ),
            (
                "https://example.org:99999/",
                "parser_or_port_error",
            ),
            (
                "https://example.org\\@example.net/",
                "ambiguous_backslash",
            ),
            (
                "https://cs--example.firebaseapp.com/",
                "hostname_needs_review",
            ),
        )

        for url, expected_error in examples:
            with self.subTest(url=url):
                result, error = self.measure(url)

                self.assertIsNone(result)
                self.assertEqual(error, expected_error)

    def test_address_length_limit(self):
        prefix = "https://example.org/"

        at_limit = prefix + "x" * (
            MAX_URL_CHARACTERS - len(prefix)
        )

        result, error = self.measure(at_limit)

        self.assertIsNone(error)
        self.assertEqual(
            result["measurements"]["url_length"],
            MAX_URL_CHARACTERS,
        )

        result, error = self.measure(at_limit + "x")

        self.assertIsNone(result)
        self.assertEqual(error, "address_too_long")

    def test_measurement_does_not_need_a_network_connection(self):
        with patch.object(
            socket.socket,
            "connect",
            side_effect=AssertionError(
                "Network connection attempted"
            ),
        ):
            public, private = extractors()

            result, error = measure_url(
                "  https://example.org/  ",
                public,
                private,
            )

        self.assertIsNone(error)
        self.assertEqual(
            result["measurements"]["url_length"],
            20,
        )


if __name__ == "__main__":
    unittest.main()