"""Calculate address measurements without visiting the website."""

import re
from urllib.parse import urlsplit

from scripts.data.url_policy import describe_url


MAX_URL_CHARACTERS = 32768

FEATURE_NAMES = (
    "url_length",
    "hostname_length",
    "path_length",
    "query_length",
    "subdomain_count",
    "hostname_hyphen_count",
    "hostname_digit_count",
    "query_parameter_count",
    "is_https",
    "host_is_ip",
    "has_userinfo",
    "has_punycode_label",
    "has_non_default_port",
    "percent_escape_count",
)


def measure_url(url, public, private):
    """Return address information and measurements, or an error."""

    if not isinstance(url, str):
        return None, "text_required"

    if len(url) > MAX_URL_CHARACTERS:
        return None, "address_too_long"

    # Browsers can interpret backslashes differently.
    if "\\" in url:
        return None, "ambiguous_backslash"

    details, error = describe_url(url, public, private)

    if error is not None:
        return None, error

    flags = details["flags"].split(";")

    if "idna_normalisation_unavailable" in flags:
        return None, "hostname_needs_review"

    parts = urlsplit(details["url"])
    hostname = details["hostname"]
    subdomain = ""

    if (
        details["host_type"] == "domain"
        and details["registered_domain"]
    ):
        subdomain = public(hostname).subdomain

    default_port = (
        443 if parts.scheme.lower() == "https" else 80
    )

    measurements = {
        "url_length": len(details["url"]),

        "hostname_length": len(hostname),

        "path_length": len(parts.path),

        "query_length": len(parts.query),

        "subdomain_count": (
            len(subdomain.split(".")) if subdomain else 0
        ),

        "hostname_hyphen_count": hostname.count("-"),

        "hostname_digit_count": sum(
            "0" <= character <= "9"
            for character in hostname
        ),

        "query_parameter_count": sum(
            bool(item)
            for item in parts.query.split("&")
        ),

        "is_https": int(
            parts.scheme.lower() == "https"
        ),

        "host_is_ip": int(
            details["host_type"] == "ip"
        ),

        "has_userinfo": int(
            parts.username is not None
        ),

        "has_punycode_label": int(
            any(
                label.startswith("xn--")
                for label in hostname.split(".")
            )
        ),

        "has_non_default_port": int(
            parts.port is not None
            and parts.port != default_port
        ),

        "percent_escape_count": len(
            re.findall(
                r"%[0-9A-Fa-f]{2}",
                parts.path + parts.query,
            )
        ),
    }

    result = {
        "details": details,
        "measurements": measurements,
    }

    return result, None