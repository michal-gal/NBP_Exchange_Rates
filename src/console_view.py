from __future__ import annotations

from collections.abc import Iterable
from decimal import Decimal, InvalidOperation

from src.console_menu import ConsoleMenu
from src.currency import Currency
from src.currency_converter import ConverterNotReadyError, CurrencyConverter
from src.menu_command import MenuCommand
from src.observer import Observer
from src.rate_table import UnknownCurrencyError


class ConsoleView(Observer):
    def print_banner(self) -> None:
        width = 56
        print("=" * width)
        print("NBP CURRENCY CONVERTER".center(width))
        print("Live rates from the National Bank of Poland".center(width))
        print("=" * width)

    def print_all(self, currencies: Iterable[Currency]) -> None:
        name_width = 28
        code_width = 8
        rate_width = 22

        print(
            f"{'Currency':<{name_width}} "
            f"{'Code':<{code_width}} "
            f"{'Rate in PLN / unit':>{rate_width}}"
        )
        print("-" * (name_width + code_width + rate_width + 2))
        for item in currencies:
            print(
                f"{item.name:<{name_width}} "
                f"{item.code:<{code_width}} "
                f"{item.rate_per_unit():>{rate_width}.4f}"
            )

    def update(self, currencies: tuple[Currency, ...]) -> None:
        print(f"\nLoaded {len(currencies)} exchange rates.\n")


class ShowCurrenciesCommand(MenuCommand):
    label = "List currencies"

    def __init__(self, view: ConsoleView, converter: CurrencyConverter):
        self._view = view
        self._converter = converter

    def execute(self) -> None:
        try:
            currencies = self._converter.currencies()
        except ConverterNotReadyError as e:
            print(f"Rates are not ready. {e}")
        else:
            self._view.print_all(currencies)


class ConvertCommand(MenuCommand):
    label = "Convert currency"

    def __init__(self, converter: CurrencyConverter):
        self._converter = converter

    def execute(self) -> None:
        text = input("Amount: ").strip().replace(",", ".")
        try:
            amount = Decimal(text)
        except InvalidOperation:
            print("Invalid amount. Enter a number, for example 12.50.")
            return
        src_code = input("From currency (for example USD): ").strip().upper()
        dst_code = input("To currency (for example PLN): ").strip().upper()
        try:
            result = self._converter.convert(amount, src_code, dst_code)
        except ValueError as e:
            print(f"Conversion failed: {e}")
        except UnknownCurrencyError as e:
            print(f"Unknown currency: {e}")
        except ConverterNotReadyError as e:
            print(f"Rates are not ready. {e}")
        else:
            print(f"\nResult: {amount} {src_code} = {result} {dst_code}")


class RefreshCommand(MenuCommand):
    label = "Refresh rates"

    def __init__(self, converter: CurrencyConverter):
        self._converter = converter

    def execute(self) -> None:
        if self._converter.refresh():
            print("Rates refreshed successfully.")
        else:
            print("Unable to refresh rates. Check your connection and try again.")


class QuitCommand(MenuCommand):
    label = "Exit"

    def __init__(self, menu: ConsoleMenu):
        self._menu = menu

    def execute(self) -> None:
        print("Goodbye.")
        self._menu.stop()
