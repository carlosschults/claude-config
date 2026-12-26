import pytest

from shop.paging import page_count, paginate


def test_paginate_first_page():
    assert paginate(list(range(10)), 1, 3) == [0, 1, 2]


def test_paginate_last_partial_page():
    assert paginate(list(range(10)), 4, 3) == [9]


def test_paginate_rejects_page_zero():
    with pytest.raises(ValueError):
        paginate([1], 0, 1)


def test_page_count_exact_multiple():
    assert page_count(9, 3) == 3
