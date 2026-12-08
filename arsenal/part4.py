import hashlib
import json
import re
import socket
import ssl
import time

from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urlparse, urljoin

import requests

BASE_URL = "https://cybercor.org"
TIMEOUT = 10


def parse_address(url: str) -> dict:
    parsed = urlparse(url)

    return {
        "scheme": parsed.scheme,
        "netloc": parsed.netloc,
        "path": parsed.path,
        "query": parsed.query,
        "fragment": parsed.fragment
    }


def absolute_links(base: str, links: list) -> list:
    return [
        urljoin(base.rstrip("/") + "/", link)
        for link in links
    ]


def extract_links(html: str) -> list:
    links = re.findall(r'href="([^"]+)"', html)
    return list(dict.fromkeys(links))


def split_links(links: list, domain: str) -> tuple:
    base = domain if "://" in domain else "https://" + domain
    host = urlparse(base).hostname

    internal = []
    external = []

    for link in links:
        full_url = urljoin(base.rstrip("/") + "/", link)
        parsed = urlparse(full_url)

        if parsed.scheme not in ("http", "https"):
            continue

        if not parsed.hostname:
            continue

        if parsed.hostname.lower() == host.lower():
            internal.append(full_url)
        else:
            external.append(full_url)

    return internal, external


class ImageFinder(HTMLParser):

    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "img":
            src = dict(attrs).get("src")

            if src is not None:
                self.images.append(src)


def page_fingerprint(url: str) -> str:
    time.sleep(1)
    response = requests.get(url, timeout=TIMEOUT)

    return hashlib.sha256(
        response.content
    ).hexdigest()


def save_headers(response) -> dict:
    with open("headers.json", "w", encoding="utf-8") as f:
        json.dump(
            dict(response.headers),
            f,
            indent=2
        )

    with open("headers.json", "r", encoding="utf-8") as f:
        return json.load(f)


def resolve(hostname: str) -> str:
    return socket.gethostbyname(hostname)


def cert_days_left(hostname: str) -> int:
    context = ssl.create_default_context()

    with socket.create_connection(
        (hostname, 443),
        timeout=TIMEOUT
    ) as sock:

        with context.wrap_socket(
            sock,
            server_hostname=hostname
        ) as secure_sock:

            expires = secure_sock.getpeercert()["notAfter"]

    timestamp = ssl.cert_time_to_seconds(expires)
    now = datetime.now(timezone.utc).timestamp()

    return int((timestamp - now) // 86400)


if __name__ == "__main__":
    try:
        print(parse_address(BASE_URL + "/path?x=1#top"))

        print(absolute_links(
            BASE_URL,
            ["/about", "/contact.html", "index.html"]
        ))

        assert parse_address(BASE_URL)["scheme"] == "https"

        print("Testul a trecut!")

        response = requests.get(BASE_URL, timeout=TIMEOUT)
        response.raise_for_status()

        links = extract_links(response.text)
        print(links)

        internal, external = split_links(links, BASE_URL)

        print(len(internal), len(external))

        parser = ImageFinder()
        parser.feed(response.text)

        print(parser.images)
        print(len(parser.images))

        headers = save_headers(response)
        print(headers.get("Content-Type"))

        hash1 = page_fingerprint(BASE_URL)
        hash2 = page_fingerprint(BASE_URL)

        print(hash1)
        print(hash2)
        print(hash1 == hash2)

        hostname = urlparse(BASE_URL).hostname

        print(resolve(hostname))
        print(cert_days_left(hostname))

    except (requests.RequestException, OSError, ValueError) as e:
        print(e)