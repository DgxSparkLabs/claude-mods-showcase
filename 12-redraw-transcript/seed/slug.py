import re


def slugify(text):
    """Turn a title into a url slug: lower case, words joined by one dash."""
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9 ]", "", text)
    return re.sub(r" +", "-", text)
