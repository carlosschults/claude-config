from text.slug import slugify, tag_slug


def test_slugify_strips_accents_and_symbols():
    assert slugify("Olá, Mundo!") == "ola-mundo"


def test_slugify_empty_after_cleanup():
    assert slugify("!!!") == ""


def test_tag_slug_prefixes():
    assert tag_slug("C# Tips") == "tag-c-tips"
