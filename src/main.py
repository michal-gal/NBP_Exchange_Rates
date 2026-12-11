from src.console_menu import ConsoleMenu
from src.console_view import (
    ConsoleView,
    ConvertCommand,
    QuitCommand,
    RefreshCommand,
    ShowCurrenciesCommand,
)
from src.conversion import ViaPlnStrategy
from src.currency_converter import CurrencyConverter
from src.fetch_data import HttpRateSource
from src.rate_parser import RateParser
from src.rate_table import RateTable

if __name__ == "__main__":
    view = ConsoleView()
    view.print_banner()
    converter = CurrencyConverter(
        HttpRateSource(), RateParser(), RateTable(), ViaPlnStrategy()
    )
    converter.attach(view)
    if not converter.refresh():
        print("Unable to download exchange rates. Choose [3] to retry.")
    menu = ConsoleMenu()
    menu.register("1", ShowCurrenciesCommand(view, converter))
    menu.register("2", ConvertCommand(converter))
    menu.register("3", RefreshCommand(converter))
    menu.register("4", QuitCommand(menu))
    menu.run()
