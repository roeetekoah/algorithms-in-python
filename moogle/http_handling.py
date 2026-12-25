from pathlib import Path
import urllib.parse
from urllib.request import url2pathname

import requests


def get_full_url(base_url: str, pagename: str) -> str:
    """
    Concatenates a base URL and a relative URL
    :param base_url: The base URL
    :param pagename: The pagename
    :return: The concatenated URL
    """
    return urllib.parse.urljoin(base_url, pagename)


def get_page_content(url: str) -> str:
    """Read a local fixture or fetch a page over HTTP."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme == "file" and not parsed.netloc:
        return Path(url2pathname(parsed.path)).read_text(encoding="utf-8")
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.text
