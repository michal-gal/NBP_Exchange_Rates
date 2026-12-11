from decimal import ROUND_HALF_UP, Decimal

import pytest
from sample_data import HUF, PLN, USD

from src.conversion import CommissionStrategy, ViaPlnStrategy


@pytest.mark.parametrize(
    "amount, src, dst, expected",
    [
        (Decimal("10"), USD, PLN, Decimal("40.00")),
        (Decimal("40"), PLN, USD, Decimal("10.00")),
        (Decimal("100"), USD, HUF, Decimal("34782.61")),
        (Decimal("10"), USD, USD, Decimal("10.00")),
        (Decimal("10"), HUF, HUF, Decimal("10.00")),
    ],
    ids=[
        "usd-to-pln",
        "pln-to-usd",
        "usd-to-huf",
        "same-currency-usd",
        "same-currency-huf",
    ],
)
def test_conversion_via_pln(amount, src, dst, expected):
    result = ViaPlnStrategy().convert(amount, src, dst)
    assert result.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) == expected


@pytest.mark.parametrize(
    "commission, amount, src, dst, expected",
    [
        (Decimal("0.05"), Decimal("10"), USD, PLN, Decimal("38.00")),
        (Decimal("0.05"), Decimal("100"), USD, HUF, Decimal("33043.48")),
    ],
    ids=["usd-to-pln-five-percent", "usd-to-huf-five-percent"],
)
def test_commission_reduces_converted_amount(commission, amount, src, dst, expected):
    result = CommissionStrategy(ViaPlnStrategy(), commission).convert(amount, src, dst)
    assert result.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) == expected


@pytest.mark.parametrize(
    "commission",
    [Decimal("1"), Decimal("-0.1")],
    ids=["one-hundred-percent", "negative-commission"],
)
def test_commission_rejects_values_outside_allowed_range(commission):
    with pytest.raises(ValueError):
        CommissionStrategy(ViaPlnStrategy(), commission)
