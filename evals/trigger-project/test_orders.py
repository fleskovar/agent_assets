from orders import page_size


def test_default_page_size_is_20():
    assert page_size(None) == 20
