"""Read website addresses without visiting their destinations."""

import ipaddress
from urllib.parse import urlsplit

import idna
import tldextract


def extractors():
    """Use the domain list included with the installed package."""

    options = {
        "suffix_list_urls": (),
        "cache_dir": None,
    }

    public = tldextract.TLDExtract(
        **options,
        include_psl_private_domains=False,
    )

    private = tldextract.TLDExtract(
        **options,
        include_psl_private_domains=True,
    )

    return public, private


def describe_url(url, public, private):
    """Return address information, or a reason it cannot be handled."""

    flags = []

    if url != url.strip():
        flags.append("outer_whitespace")

    url = url.strip()

    if not url or any(
        character.isspace()
        or ord(character) < 32
        or ord(character) == 127
        for character in url
    ):
        return None, "blank_or_whitespace_or_control_character"

    try:
        parts = urlsplit(url)

        if parts.scheme.lower() not in ("http", "https"):
            return None, "unsupported_scheme"

        hostname = (parts.hostname or "").lower().rstrip(".")

        if not hostname:
            return None, "missing_hostname"

        # Reading this property also checks the port's format and range.
        parts.port

    except ValueError:
        return None, "parser_or_port_error"

    try:
        address = ipaddress.ip_address(hostname)

        hostname = address.compressed
        registered_domain = ""
        domain_group = "ip:" + hostname
        host_type = "ip"

        flags.append("ip_hostname")

    except ValueError:
        host_type = "domain"

        try:
            hostname = idna.encode(
                hostname,
                uts46=True,
            ).decode("ascii").lower()

        except idna.IDNAError:
            flags.append("idna_normalisation_unavailable")

        public_result = public(hostname)
        private_result = private(hostname)

        registered_domain = (
            public_result.top_domain_under_public_suffix
        )

        if (
            private_result.suffix
            and not private_result.top_domain_under_public_suffix
        ):
            flags.append("bare_private_suffix")

        if registered_domain:
            domain_group = "domain:" + registered_domain

        else:
            domain_group = "host:" + hostname
            flags.append("hostname_fallback_group")

    if parts.username is not None:
        flags.append("userinfo_present")

    if parts.fragment:
        flags.append("fragment_present")

    details = {
        "url": url,
        "hostname": hostname,
        "registered_domain": registered_domain,
        "domain_group": domain_group,
        "host_type": host_type,
        "flags": ";".join(flags),
    }

    return details, None