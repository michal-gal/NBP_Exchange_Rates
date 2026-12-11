# Architektura i wzorce projektowe

Aplikacja pobiera tabelę średnich kursów walut NBP w formacie XML, przekształca ją w obiekty walut, przechowuje kursy w pamięci i udostępnia konwersję przez interfejs konsolowy. Moduły są rozdzielone według odpowiedzialności, a `main.py` składa konkretne implementacje w działającą aplikację.

Diagramy zapisano w Mermaid. Są renderowane m.in. w GitHub i w edytorach obsługujących Mermaid.

## Podział na moduły

| Moduł | Odpowiedzialność |
| --- | --- |
| `src/currency.py` | Model waluty i wyliczenie kursu jednej jednostki. |
| `src/fetch_data.py` | Abstrakcja źródła danych oraz pobieranie XML z HTTP lub pliku. |
| `src/rate_parser.py` | Parsowanie XML, walidacja pól i tworzenie obiektów walut. |
| `src/rate_table.py` | Przechowywanie walut, wyszukiwanie, iteracja i powiadamianie obserwatorów. |
| `src/observer.py` | Interfejs obserwatora tabeli kursów. |
| `src/conversion.py` | Interfejs i implementacje algorytmów konwersji. |
| `src/currency_converter.py` | Koordynacja pobierania, parsowania, stanów i konwersji. |
| `src/menu_command.py` | Interfejs polecenia menu. |
| `src/console_menu.py` | Rejestracja i obsługa poleceń konsolowych. |
| `src/console_view.py` | Prezentacja danych i implementacje poleceń użytkownika. |
| `src/main.py` | Tworzenie obiektów i wstrzykiwanie zależności. |

## Diagram komponentów i przepływ danych

```mermaid
flowchart LR
    User[Użytkownik] --> Menu[ConsoleMenu]
    Menu --> Commands[Polecenia menu]
    Commands --> Converter[CurrencyConverter]
    Converter --> Source[RateSource]
    Converter --> Parser[RateParser]
    Converter --> Table[RateTable]
    Converter --> Strategy[ConversionStrategy]
    Source --> Http[HttpRateSource]
    Source --> File[FileRateSource]
    Strategy --> ViaPln[ViaPlnStrategy]
    Strategy --> Commission[CommissionStrategy]
    Table --> Observer[Observer]
    Observer --> View[ConsoleView]
    Main[main.py: składanie zależności] -. tworzy .-> Menu
    Main -. tworzy .-> Converter
    Main -. rejestruje .-> View
```

W zwykłym uruchomieniu `main.py` wybiera `HttpRateSource`, `ViaPlnStrategy` i pozostałe konkretne obiekty. Testy mogą zamiast źródła HTTP przekazać źródło plikowe. Interfejs konsolowy komunikuje się z logiką aplikacji przez `CurrencyConverter`, zamiast samodzielnie pobierać i parsować XML.

## Diagram sekwencji: odświeżenie i konwersja

```mermaid
sequenceDiagram
    actor U as Użytkownik
    participant M as ConsoleMenu
    participant C as RefreshCommand / ConvertCommand
    participant CC as CurrencyConverter
    participant S as RateSource
    participant P as RateParser
    participant T as RateTable
    participant V as ConversionStrategy

    U->>M: wybór polecenia
    M->>C: execute()
    alt odświeżenie
        C->>CC: refresh()
        CC->>S: fetch()
        S-->>CC: surowe bajty XML
        CC->>P: parse(bajty)
        P-->>CC: lista Currency
        CC->>T: load(waluty)
        T-->>CC: dane zapisane
        CC-->>C: True / False
        C-->>U: komunikat o wyniku
    else konwersja
        C->>U: zapytanie o kwotę i kody walut
        U-->>C: dane wejściowe
        C->>CC: convert(kwota, źródło, cel)
        CC->>T: get(kod źródłowy i docelowy)
        T-->>CC: obiekty Currency
        CC->>V: convert(kwota, źródło, cel)
        V-->>CC: wynik przed zaokrągleniem
        CC-->>C: wynik zaokrąglony do 2 miejsc
        C-->>U: wynik konwersji
    end
```

Odświeżenie nieudane z powodu błędu wejścia/wyjścia lub błędu parsowania ustawia stan błędu i zwraca `False`. Konwersja korzysta z ostatnio poprawnie załadowanej tabeli; jeśli konwerter nie jest gotowy albo kod waluty jest nieznany, odpowiedni wyjątek obsługuje polecenie konsolowe.

## Diagram stanów konwertera

```mermaid
stateDiagram-v2
    [*] --> NoData
    NoData --> Ready: refresh() zakończone powodzeniem
    NoData --> Error: refresh() kończy się błędem
    Ready --> Ready: refresh() zakończone powodzeniem
    Ready --> Error: refresh() kończy się błędem
    Error --> Ready: ponowne refresh() zakończone powodzeniem
    Error --> Error: refresh() kończy się błędem

    NoData: convert() i currencies() zgłaszają ConverterNotReadyError
    Ready: convert() przelicza i zaokrągla
    Ready: currencies() udostępnia iterator
    Error: convert() i currencies() zgłaszają ConverterNotReadyError
```

`refresh()` jest zaimplementowane wspólnie w bazowej klasie `ConverterState`; stan zmienia się na `ReadyState` po udanym odświeżeniu albo `ErrorState` po błędzie. Przy nieudanym odświeżeniu tabela może nadal zawierać poprzednie kursy, ale konwerter blokuje ich użycie do czasu udanego odświeżenia.

## Zastosowane wzorce projektowe

### Strategia

Interfejs `RateSource` ma dwie implementacje: `HttpRateSource` pobiera dane z NBP, a `FileRateSource` czyta dane z pliku. `CurrencyConverter` używa interfejsu, dzięki czemu źródło można podmienić bez zmiany logiki konwersji.

Drugim przykładem jest `ConversionStrategy`: `ViaPlnStrategy` przelicza przez złotego, a `CommissionStrategy` implementuje wariant z prowizją. Strategię przekazuje się konwerterowi przy tworzeniu aplikacji. Umożliwia to wybór algorytmu bez umieszczania jego szczegółów w `CurrencyConverter`.

### Stan

`CurrencyConverter` deleguje operacje `convert`, `currencies` i `refresh` do aktualnego obiektu stanu: `NoDataState`, `ReadyState` albo `ErrorState`. Przed pierwszym poprawnym pobraniem i po nieudanym odświeżeniu konwersja/listowanie zgłaszają `ConverterNotReadyError`. Po udanym odświeżeniu konwerter przechodzi do `ReadyState`.

### Obserwator

`RateTable` jest podmiotem, a `Observer` określa interfejs obserwatora. Po `load()` tabela wywołuje `update()` z krotką załadowanych walut. `ConsoleView` implementuje ten interfejs i informuje o liczbie załadowanych walut. Tabela nie musi znać konkretnego widoku.

### Iterator

`RateTable.__iter__()` zwraca `CurrencyIterator`, który udostępnia waluty po kolei, bez ujawniania przechowywanego słownika. Iterator otrzymuje listę utworzoną na podstawie bieżących wartości tabeli, więc zachowuje migawkę danych i własny indeks.

### Polecenie

`MenuCommand` definiuje `execute()`. Polecenia `ShowCurrenciesCommand`, `ConvertCommand`, `RefreshCommand` i `QuitCommand` kapsułkują działania użytkownika. `ConsoleMenu` przechowuje je pod klawiszami i uruchamia bez rozbudowanego łańcucha warunków dla każdej opcji.

### Fasada

`CurrencyConverter` jest uproszczonym punktem dostępu do pobierania/odświeżania danych, listy walut i konwersji. Ukrywa przed poleceniami konsolowymi współpracę między źródłem danych, parserem, tabelą i strategią.

### Dekorator — wariant strategii prowizyjnej

`CommissionStrategy` przechowuje inną `ConversionStrategy`, wywołuje ją, a następnie modyfikuje wynik o prowizję. Ponieważ implementuje ten sam interfejs i opakowuje strategię bazową, działa również jak prosty dekorator. Prowizja musi należeć do zakresu od 0 (włącznie) do 1 (wyłącznie).

## Zasady projektowe i ograniczenia

- **S — Single Responsibility Principle (pojedyncza odpowiedzialność): w dużej mierze spełniona.** Klasy mają wyraźnie wydzielone role: `RateParser` parsuje dane, źródła pobierają bajty, `RateTable` przechowuje waluty, a `ConsoleView` prezentuje dane. `CurrencyConverter` koordynuje te elementy, co jest jego rolą, ale `RateTable` łączy przechowywanie, iterację i powiadamianie obserwatorów. Są to powiązane zadania tabeli, choć przy dalszym rozroście mogłyby wymagać rozdzielenia.
- **O — Open/Closed Principle (otwarte/zamknięte): częściowo spełniona.** Można dodać implementację `RateSource`, `ConversionStrategy`, `Observer` lub `MenuCommand`, nie zmieniając klas korzystających z tych interfejsów. Nowe polecenie trzeba jednak zarejestrować w `main.py`, a nowe formaty danych, stany czy reguły zaokrąglania mogą wymagać zmian w istniejących klasach. Rozszerzalność jest więc dobra w głównych punktach wymiany, ale nie obejmuje całego systemu.
- **L — Liskov Substitution Principle (podstawienie Liskov): zgodność jest założona przez kontrakty i częściowo sprawdzana testami.** `HttpRateSource` i `FileRateSource` zwracają bajty zgodnie z kontraktem `RateSource`, a strategie udostępniają tę samą metodę `convert`. Testy korzystają ze źródła plikowego zamiast HTTP. Nie jest to formalny dowód zgodności wszystkich przyszłych implementacji; każda z nich musi zachować oczekiwane typy i zachowanie, np. zgłaszać obsługiwane błędy pobierania.
- **I — Interface Segregation Principle (segregacja interfejsów): w dużej mierze spełniona.** Interfejsy `RateSource`, `Observer`, `ConversionStrategy` i `MenuCommand` są małe i zawierają po jednej metodzie. Klasy klientów nie muszą implementować nieużywanych operacji. `ConverterState` ma więcej metod, ale opisują one operacje, które konwerter deleguje do aktualnego stanu.
- **D — Dependency Inversion Principle (odwrócenie zależności): częściowo spełniona.** `CurrencyConverter` przyjmuje przez konstruktor abstrakcje `RateSource` i `ConversionStrategy`, a `RateTable` powiadamia abstrakcję `Observer`. Jednocześnie konwerter zależy bezpośrednio od konkretnych klas `RateParser` i `RateTable`, a polecenia i widoki od konkretnego `CurrencyConverter`. `main.py` składa konkretne implementacje, co jest zamierzone, ale nie wszystkie zależności wysokiego poziomu są odwrócone przez interfejsy.

**Wniosek:** projekt stosuje SOLID jako kierunek projektowy, ale nie można powiedzieć, że wszystkie zasady są spełnione w pełni. Najmocniej widać małe interfejsy oraz rozdzielenie głównych odpowiedzialności. Największym odstępstwem jest częściowe odwrócenie zależności; rozszerzalność i zgodność z LSP również zależą od zakresu kontraktów oraz testów.

- **Precyzja obliczeń:** kwoty i kursy używają `Decimal`; wynik jest zaokrąglany do dwóch miejsc metodą `ROUND_HALF_UP`.
- **Ograniczenia:** parser i tabela są konkretnymi zależnościami, a zasada zaokrąglania jest ustalona w `ReadyState`. Pobranie HTTP ma timeout 10 sekund.

## Uruchamianie i testowanie

Wymagany jest Python 3.10 lub nowszy oraz `uv`. W katalogu projektu:

```bash
uv sync
uv run python -m src.main
uv run pytest
```

Testy korzystają z lokalnych danych i nie wymagają połączenia z NBP.
