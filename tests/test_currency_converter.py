from decimal import Decimal

import pytest
from sample_data import SAMPLE_PATH

from src.conversion import CommissionStrategy, ViaPlnStrategy
from src.currency_converter import ConverterNotReadyError, CurrencyConverter
from src.fetch_data import FileRateSource, RateSource
from src.rate_parser import RateParser
from src.rate_table import RateTable, UnknownCurrencyError


class FlakySource(RateSource):
    def __init__(self, data: bytes):
        self._data = data
        self._calls = 0

    def fetch(self) -> bytes:
        self._calls += 1
        if self._calls == 1:
            raise OSError("brak sieci")
        return self._data


def test_convert_raises_before_first_successful_refresh(fresh_converter):
    with pytest.raises(ConverterNotReadyError):
        fresh_converter.convert(Decimal("10"), "USD", "PLN")


def test_currencies_raises_before_first_successful_refresh(fresh_converter):
    with pytest.raises(ConverterNotReadyError):
        fresh_converter.currencies()


def test_convert_returns_amount_after_successful_refresh(ready_converter):
    assert ready_converter.convert(Decimal("10"), "USD", "PLN") == Decimal("40.00")


def test_currencies_returns_all_loaded_currencies_after_refresh(ready_converter):
    assert len(list(ready_converter.currencies())) == 3


def test_convert_rejects_negative_amount(ready_converter):
    with pytest.raises(ValueError):
        ready_converter.convert(Decimal("-1"), "USD", "PLN")


def test_convert_raises_for_unknown_currency_code(ready_converter):
    with pytest.raises(UnknownCurrencyError):
        ready_converter.convert(Decimal("10"), "XYZ", "PLN")


def test_convert_fails_after_refresh_cannot_read_rate_file():
    context = CurrencyConverter(
        FileRateSource("bad.xml"), RateParser(), RateTable(), ViaPlnStrategy()
    )
    context.refresh()

    with pytest.raises(
        ConverterNotReadyError, match="Downloading currency rates failed"
    ):
        context.convert(Decimal("10"), "USD", "PLN")


def test_first_refresh_failure_blocks_conversion():
    data = FileRateSource(SAMPLE_PATH).fetch()
    flaky = CurrencyConverter(
        FlakySource(data), RateParser(), RateTable(), ViaPlnStrategy()
    )

    flaky.refresh()
    with pytest.raises(
        ConverterNotReadyError, match="Downloading currency rates failed"
    ):
        flaky.convert(Decimal("10"), "USD", "PLN")


def test_successful_refresh_recovers_after_failure():
    data = FileRateSource(SAMPLE_PATH).fetch()
    flaky = CurrencyConverter(
        FlakySource(data), RateParser(), RateTable(), ViaPlnStrategy()
    )
    flaky.refresh()
    with pytest.raises(
        ConverterNotReadyError, match="Downloading currency rates failed"
    ):
        flaky.convert(Decimal("10"), "USD", "PLN")
    flaky.refresh()
    assert flaky.convert(Decimal("10"), "USD", "PLN") == Decimal("40.00")


def test_converter_uses_commission_strategy():
    commission = CurrencyConverter(
        FileRateSource(SAMPLE_PATH),
        RateParser(),
        RateTable(),
        CommissionStrategy(ViaPlnStrategy(), Decimal("0.05")),
    )
    commission.refresh()
    assert commission.convert(Decimal("10"), "USD", "PLN") == Decimal("38.00")


class BadSource(RateSource):
    def __init__(self, data: bytes):
        self._data = data

    def fetch(self) -> bytes:
        return self._data


@pytest.mark.parametrize(
    "data",
    [
        b"to nie jest xml",
        b"<tabela_kursow><pozycja><nazwa_waluty>x</nazwa_waluty></pozycja></tabela_kursow>",
        b"<tabela_kursow><pozycja><nazwa_waluty>x</nazwa_waluty><przelicznik>1</przelicznik>"
        b"<kod_waluty>XXX</kod_waluty><kurs_sredni>abc</kurs_sredni></pozycja></tabela_kursow>",
    ],
    ids=["not-xml", "missing-required-fields", "invalid-average-rate"],
)
def test_invalid_rate_data_blocks_conversion_after_refresh_failure(data):
    converter = CurrencyConverter(
        BadSource(data), RateParser(), RateTable(), ViaPlnStrategy()
    )
    assert converter.refresh() is False
    with pytest.raises(ConverterNotReadyError, match="failed"):
        converter.convert(Decimal("10"), "USD", "PLN")
