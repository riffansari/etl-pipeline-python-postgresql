# Python ETL Pipeline: Fake Store API to PostgreSQL

A small Python ETL project that extracts product and user records from the [Fake Store API](https://fakestoreapi.com/), reshapes selected fields with pandas, and loads the results into PostgreSQL. It demonstrates a straightforward, code-based ETL workflow and includes unit tests for the transformation layer.

## Project overview

The pipeline has three stages:

1. **Extract** product and user JSON from `/products` and `/users`.
2. **Transform** product columns and flatten selected nested user name and address fields.
3. **Load** the resulting data frames into PostgreSQL tables named `products` and `users`.

The entry point runs both datasets in sequence. This is a learning and portfolio project; it is not configured as a scheduled or production service.

## Architecture and workflow

```mermaid
flowchart LR
    API[Fake Store API\n/products and /users]
    EX[Extract\nrequests + pandas]
    TR[Transform\nrename, select, flatten]
    LD[Load\nSQLAlchemy + pandas to_sql]
    DB[(PostgreSQL\nproducts and users tables)]
    ENV[.env\nDB connection settings]
    RUN[main.py\nrun_pipeline]

    RUN --> EX
    API --> EX
    EX --> TR
    TR --> LD
    ENV -. connection settings .-> LD
    LD --> DB
```

An editable Mermaid source is available in [`etl-architecture.mmd`](etl-architecture.mmd).

## Technologies

- Python
- `requests` for HTTP requests
- `pandas` for tabular transformations and SQL loading
- SQLAlchemy with the PostgreSQL driver for database connectivity
- `python-dotenv` to read local settings from `.env`
- `pytest` for transformation unit tests
- PostgreSQL as the destination database

## Repository structure

```text
.
├── ETL/
│   ├── extract.py       # Fetch products and users
│   ├── transform.py     # Select, rename, and flatten fields
│   └── load.py          # Write data frames to PostgreSQL
├── tests/
│   └── test_transform.py
├── main.py              # Runs extraction, transformation, and loading
├── etl-architecture.mmd # Architecture diagram source
└── README.md
```

## Data model

`pandas.DataFrame.to_sql()` creates/replaces the destination tables based on the transformed data. The code does not declare explicit SQL DDL, primary keys, indexes, constraints, or relationships. PostgreSQL types below describe the expected types inferred from the current pandas values; exact SQL types can depend on the data and pandas/SQLAlchemy versions.

### `products`

| Column | Expected type | Source |
| --- | --- | --- |
| `product_id` | BIGINT | API `id` |
| `product_name` | TEXT | API `title` |
| `product_price` | FLOAT | API `price`, converted to Python float |
| `product_category` | TEXT | API `category` |
| `description` | TEXT | API `description` |

The API's `rating` field is not included in the destination table.

### `users`

| Column | Expected type | Source |
| --- | --- | --- |
| `user_id` | BIGINT | API `id` |
| `user_email` | TEXT | API `email` |
| `username` | TEXT | API `username` |
| `first_name` | TEXT | API `name.firstname` |
| `last_name` | TEXT | API `name.lastname` |
| `street` | TEXT | API `address.street` |
| `city` | TEXT | API `address.city` |
| `zipcode` | TEXT | API `address.zipcode` |

Other API user fields, including phone and geolocation, are not loaded.

## Requirements

- Python 3.10 or newer
- A reachable PostgreSQL server and an existing target database
- Network access to `fakestoreapi.com`

The repository currently has no dependency lockfile or requirements file. Install the libraries used by the code and tests:

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
.venv\Scripts\Activate.ps1

python -m pip install pandas requests sqlalchemy python-dotenv psycopg2-binary pytest
```

## Configuration

Create a local `.env` file in the project root. `.gitignore` excludes `.env`; keep real credentials out of source control.

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_USER=your_postgres_user
DB_PASSWORD=replace_with_your_local_password
DB_NAME=your_existing_database
```

These are the variable names read by `ETL/load.py`. The database must already exist, and the configured user must be able to create and replace tables in it. If a credential that was previously committed or shared was real, rotate it; removing it from the current file does not remove it from Git history.

## Run the pipeline

From the repository root, with the virtual environment active and `.env` configured:

```bash
python main.py
```

The script writes progress messages to the console and `etl.log`. On a successful run, it loads the transformed data to `products` and `users` in the configured database.

**Caution:** each load uses `if_exists='replace'`, so an existing table with either name is dropped and recreated. Back up or use a disposable database if those tables contain data you need to retain.

## Run the tests

```bash
python -m pytest -q
```

The current tests exercise the product and user transformation functions with sample data. They do not call the API or connect to PostgreSQL.

## Current limitations and next steps

- No request timeout, retry policy, pagination, or response schema validation is configured.
- The load replaces the destination tables on each run; it is not incremental or upsert-based.
- The two table loads are separate operations. There is no pipeline-wide transaction or rollback strategy.
- `main.py` catches exceptions and logs them without re-raising, so a failed pipeline may not return a failure exit code to a scheduler.
- Database settings are read at module import time, and the connection URL is assembled directly from the environment values.
- The tests cover transformations only; extraction, loading, configuration, and failure paths have no automated test coverage in this repository.
- No dependency manifest, automated CI workflow, or deployment/scheduling setup is included.

Useful follow-up work would be to add pinned dependencies, a safe `.env.example`, HTTP timeouts/retries, schema validation, incremental loading, explicit database schema definitions, integration tests with a disposable database, and a nonzero exit status on failure.
