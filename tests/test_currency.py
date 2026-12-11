from decimal import Decimal

import pytest
from sample_data import HUF, USD

from src.currency import Currency


def test_usd_rate_per_unit_returns_quoted_rate():
    assert USD.rate_per_unit() == Decimal("4.00")


def test_huf_rate_per_unit_divides_quote_by_multiplier():
    assert HUF.rate_per_unit() == Decimal("0.0115")


def test_zero_multiplier_raises_value_error():
    with pytest.raises(ValueError):
        Currency("Currency", "CUR", Decimal("1"), 0)
