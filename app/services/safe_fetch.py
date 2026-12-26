import socket
import ipaddress
import httpx
from urllib.parse import urlparse, urljoin

MAX_RESPONSE_SIZE = 2 * 1024 * 1024
MAX_REDIRECTS = 5


def validate_url(url: str):
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed")

    if not parsed.hostname:
        raise ValueError("Invalid URL")

    if parsed.username or parsed.password:
        raise ValueError("Credentials in URLs are not allowed")

    if parsed.port and parsed.port not in (80, 443):
        raise ValueError("This port is not allowed")

    hostname = parsed.hostname

    if hostname.lower() == "localhost":
        raise ValueError("Localhost is not allowed")

    try:
        addresses = socket.getaddrinfo(
            hostname,
            parsed.port or (443 if parsed.scheme == "https" else 80),
            type=socket.SOCK_STREAM
        )
    except socket.gaierror:
        raise ValueError("Could not resolve hostname")

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])
        if not ip.is_global:
            raise ValueError("Private network addresses are not allowed")

    return url


def safe_fetch(url: str):
    current_url = url
    headers = {"User-Agent": "AgentSearchEngine/1.0"}

    with httpx.Client(
        timeout=15,
        follow_redirects=False,
        trust_env=False
    ) as client:

        for attempt in range(MAX_REDIRECTS + 1):
            validate_url(current_url)

            with client.stream("GET", current_url, headers=headers) as response:

                if response.status_code in (301, 302, 303, 307, 308):
                    location = response.headers.get("location")

                    if not location:
                        raise ValueError("Redirect destination missing")

                    if attempt == MAX_REDIRECTS:
                        raise ValueError("Too many redirects")

                    current_url = urljoin(str(response.url), location)
                    continue

                response.raise_for_status()

                content_type = response.headers.get("content-type", "")

                if "text/html" not in content_type.lower():
                    raise ValueError("URL does not return HTML")

                content_length = response.headers.get("content-length")

                if content_length and int(content_length) > MAX_RESPONSE_SIZE:
                    raise ValueError("Page is too large")

                chunks = []
                total_size = 0

                for chunk in response.iter_bytes():
                    total_size += len(chunk)

                    if total_size > MAX_RESPONSE_SIZE:
                        raise ValueError("Page exceeded size limit")

                    chunks.append(chunk)

                html = b"".join(chunks).decode(
                    response.encoding or "utf-8",
                    errors="replace"
                )

                return {
                    "url": str(response.url),
                    "html": html,
                    "content_type": content_type
                }

    raise ValueError("Unable to fetch page")
