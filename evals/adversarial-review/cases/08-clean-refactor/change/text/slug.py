import re
import unicodedata


def _to_slug(value):
    ascii_only = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-zA-Z0-9]+", "-", ascii_only).strip("-").lower()


def slugify(title):
    return _to_slug(title)


def tag_slug(tag):
    return "tag-" + _to_slug(tag)
