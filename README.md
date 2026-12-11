# Kantor - NBP Exchange Rates

A Python application that fetches current currency exchange rates from the National Bank of Poland (NBP) and performs currency conversions.

## Features

- Fetches real-time data from NBP (XML format).
- Supports various currencies.
- Simple console interface for easy interaction.

## How to run

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Clone the repository:
   ```bash
   git clone https://github.com/michal-gal/NBP_Exchange_Rates.git
   ```
3. Navigate to the project folder:
   ```bash
   cd Kantor
   ```
4. Install the project environment:
   ```bash
   uv sync
   ```
5. Run the application:
   ```bash
   uv run python -m src.main
   ```

## Tests

Run the test suite with:

```bash
uv run pytest
```

## Code quality

Check lint issues and import ordering with:

```bash
uv run ruff check .
```

Check formatting or format the Python code with:

```bash
uv run ruff format --check .
uv run ruff format .
```

## Documentation

Architecture, responsibilities, design patterns, and diagrams are described in [docs/architecture.md](docs/architecture.md).

## Requirements

- Python 3.10 or newer
