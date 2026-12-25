from sizes import page_size


def test_the_default_is_20():
    assert page_size() == 20
