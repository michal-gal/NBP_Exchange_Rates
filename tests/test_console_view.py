from src.console_menu import ConsoleMenu
from src.console_view import (
    ConsoleView,
    ConvertCommand,
    QuitCommand,
    ShowCurrenciesCommand,
)
from src.conversion import ViaPlnStrategy
from src.currency_converter import CurrencyConverter
from src.fetch_data import FileRateSource
from src.rate_parser import RateParser
from src.rate_table import RateTable


def test_show_currencies_reports_when_converter_has_no_data(capsys):
    converter = CurrencyConverter(
        FileRateSource("bad.xml"), RateParser(), RateTable(), ViaPlnStrategy()
    )
    ShowCurrenciesCommand(ConsoleView(), converter).execute()
    assert "Download currency rates first" in capsys.readouterr().out


def test_currency_list_has_aligned_column_headers(capsys, ready_converter):
    ConsoleView().print_all(ready_converter.currencies())
    output = capsys.readouterr().out

    assert "Currency" in output
    assert "Code" in output
    assert "Rate in PLN / unit" in output


def test_menu_displays_numbered_options_and_prompt(monkeypatch, capsys):
    menu = ConsoleMenu()
    menu.register("4", QuitCommand(menu))

    def select_exit(prompt=""):
        print(prompt, end="")
        return "4"

    monkeypatch.setattr("builtins.input", select_exit)

    menu.run()
    output = capsys.readouterr().out

    assert "[4] Exit" in output
    assert "Select an option:" in output
    assert "Goodbye." in output


def test_quit_command_stops_menu():
    menu = ConsoleMenu()
    menu._running = True
    QuitCommand(menu).execute()
    assert menu._running is False


def test_convert_command_displays_converted_amount(
    monkeypatch, capsys, ready_converter
):
    answers = iter(["10", "usd", "pln"])
    monkeypatch.setattr("builtins.input", lambda _="": next(answers))
    ConvertCommand(ready_converter).execute()
    assert "10 USD = 40.00 PLN" in capsys.readouterr().out


def test_convert_command_reports_non_numeric_amount(
    monkeypatch, capsys, ready_converter
):
    monkeypatch.setattr("builtins.input", lambda _="": "abc")
    ConvertCommand(ready_converter).execute()
    assert "Invalid amount" in capsys.readouterr().out
