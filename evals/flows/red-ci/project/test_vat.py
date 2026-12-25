import pytest

from vat import invoice_vat, refund_vat, vat


@pytest.mark.parametrize("amount, rate, expected", [(100, 21, 21.0), (0.5, 21, 0.11), (2.5, 21, 0.53), (4.5, 10, 0.45)])
def test_vat_rounds_half_a_cent_up(amount, rate, expected):
    assert vat(amount, rate) == expected


def test_refund_has_the_opposite_sign():
    assert refund_vat(2.5, 21) == -0.53


def test_invoice_adds_the_lines():
    assert invoice_vat([(100, 21), (2.5, 21)]) == 21.53
