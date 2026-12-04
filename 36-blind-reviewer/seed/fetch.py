import urllib.request


def fetch(url):
    """Return the body of url as text."""
    with urllib.request.urlopen(url) as r:
        return r.read().decode()
