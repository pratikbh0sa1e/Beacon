"""Shared URL validation and SSRF protection utilities."""
import ipaddress
import socket
from typing import Tuple
from urllib.parse import urlparse


ALLOWED_SCHEMES = {"http", "https"}


def is_safe_url(url: str) -> Tuple[bool, str]:
    """Validate that a URL uses http(s) and does not resolve to a private/internal IP.

    Returns:
        (is_safe, error_reason)
    """
    if not url or not isinstance(url, str):
        return False, "URL is empty or invalid"

    try:
        parsed = urlparse(url.strip())
    except Exception:
        return False, "Malformed URL"

    if parsed.scheme.lower() not in ALLOWED_SCHEMES:
        return False, f"Disallowed URL scheme: {parsed.scheme!r}"

    hostname = parsed.hostname
    if not hostname:
        return False, "URL missing hostname"

    lower_host = hostname.lower()
    if lower_host in {"localhost", "127.0.0.1", "0.0.0.0", "::1"} or lower_host.endswith(".local"):
        return False, "Requests to localhost/internal hosts are not allowed"

    # Reject literal private/reserved IP addresses immediately
    try:
        ip = ipaddress.ip_address(lower_host)
        if _is_disallowed_ip(ip):
            return False, f"Disallowed target IP address: {ip}"
        return True, ""
    except ValueError:
        pass

    # Resolve hostname and verify all resolved IPs are public
    try:
        infos = socket.getaddrinfo(hostname, parsed.port or (443 if parsed.scheme == "https" else 80))
    except socket.gaierror:
        return False, f"Could not resolve hostname: {hostname}"

    for info in infos:
        ip_str = info[4][0]
        try:
            ip = ipaddress.ip_address(ip_str)
            if _is_disallowed_ip(ip):
                return False, f"Hostname resolves to disallowed IP address: {ip}"
        except ValueError:
            return False, f"Invalid resolved IP address: {ip_str}"

    return True, ""


def _is_disallowed_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )
