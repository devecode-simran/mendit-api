from pricing import DELIVERY_FEE, FREE_DELIVERY_THRESHOLD, quote


def test_empty_cart_is_zero():
    result = quote(0)
    assert result.delivery_fee == 0
    assert result.discount == 0
    assert result.total == 0


def test_below_threshold_pays_delivery():
    result = quote(100)
    assert result.delivery_fee == DELIVERY_FEE
    assert result.discount == 0
    assert result.total == 129


def test_at_threshold_gets_free_delivery_and_discount():
    result = quote(FREE_DELIVERY_THRESHOLD)
    assert result.delivery_fee == 0
    assert result.discount == round(FREE_DELIVERY_THRESHOLD * 0.05, 2)
    assert result.total == round(FREE_DELIVERY_THRESHOLD - result.discount, 2)


def test_quote_rounds_to_two_decimals():
    result = quote(501.11)
    assert result.discount == round(501.11 * 0.05, 2)
    assert result.total == round(501.11 - result.discount, 2)
