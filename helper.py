"""Hostname helpers for the hostname-only phishing model."""
import ipaddress
from urllib.parse import urlsplit

from feature_ext import TWO_LEVEL_SUFFIXES


def extract_hostname(url) -> str:
    """Return only the hostname of a URL: lowercase, without scheme, port, path, query or a leading 'www.'.

    https://www.Example.com:8080/login?id=1  ->  example.com
    paypa1-login.xyz/verify                  ->  paypa1-login.xyz
    """
    url = str(url).strip().lower()
    if "://" not in url:
        url = "http://" + url          # urlsplit only finds the hostname when a scheme is present
    try:
        host = urlsplit(url).hostname or ""
    except ValueError:                 # malformed URL, e.g. broken IPv6 brackets
        host = urlsplit(url.replace("[", "").replace("]", "")).hostname or ""
    host = host.rstrip(".")
    return host[4:] if host.startswith("www.") else host


def registered_domain(host: str) -> str:
    """The part of a hostname that someone registers, used to group a train/test split.

    a.b.firebaseapp.com -> firebaseapp.com,  news.bbc.co.uk -> bbc.co.uk,  IP addresses stay as they are.
    """
    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        pass
    labels = host.split(".")
    n = 3 if ".".join(labels[-2:]) in TWO_LEVEL_SUFFIXES else 2
    return ".".join(labels[-n:])
