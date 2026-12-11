from decimal import Decimal

import pytest
from sample_data import SAMPLE

from src.rate_parser import RateParseError, RateParser


@pytest.fixture
def by_code_dict():
    parser = RateParser()
    data_utf8 = SAMPLE.encode("utf-8")
    currencies = parser.parse(data_utf8)
    by_code = {c.code: c for c in currencies}
    return by_code


def test_parse_adds_pln_currency(by_code_dict):
    assert "PLN" in by_code_dict


def test_parse_converts_huf_quote_to_single_unit_rate(by_code_dict):
    assert by_code_dict["HUF"].rate_per_unit() == Decimal("0.0115")


def test_parse_preserves_currency_names_from_utf8_xml(by_code_dict):
    assert by_code_dict["USD"].name == "dolar amerykański"


def test_parse_preserves_currency_names_from_iso_8859_2_xml():
    parser = RateParser()
    SAMPLE_ISO = SAMPLE.replace('encoding="utf-8"', 'encoding="ISO-8859-2"')
    data_iso = SAMPLE_ISO.encode("iso-8859-2")
    currencies_iso = parser.parse(data_iso)
    by_code = {c.code: c for c in currencies_iso}
    assert by_code["USD"].name == "dolar amerykański"


def test_parse_raises_rate_parse_error_for_malformed_xml():
    with pytest.raises(RateParseError):
        RateParser().parse(b"to nie jest xml")


@pytest.mark.parametrize(
    "data",
    [
        b"to nie jest xml",
        b"<tabela_kursow><pozycja><nazwa_waluty>x</nazwa_waluty></pozycja></tabela_kursow>",
        b"<tabela_kursow><pozycja><nazwa_waluty>x</nazwa_waluty><przelicznik>1</przelicznik>"
        b"<kod_waluty>XXX</kod_waluty><kurs_sredni>abc</kurs_sredni></pozycja></tabela_kursow>",
        b"<tabela_kursow><pozycja><nazwa_waluty>x</nazwa_waluty><przelicznik>abc</przelicznik>"
        b"<kod_waluty>XXX</kod_waluty><kurs_sredni>1,0</kurs_sredni></pozycja></tabela_kursow>",
    ],
    ids=[
        "not-xml",
        "missing-required-fields",
        "invalid-average-rate",
        "invalid-multiplier",
    ],
)
def test_parse_rejects_invalid_rate_data(data):
    with pytest.raises(RateParseError):
        RateParser().parse(data)
