from sample_data import SAMPLE_PATH

from src.fetch_data import FileRateSource
from src.rate_parser import RateParser


def test_file_source_loads_sample_xml_rates():
    source = FileRateSource(SAMPLE_PATH)
    data = source.fetch()
    parser = RateParser()
    currencies = parser.parse(data)
    assert len(currencies) == 3
