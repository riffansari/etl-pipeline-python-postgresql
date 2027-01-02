# ETL Pipeline: Fake Store API to PostgreSQL (Python + Docker)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)
![CI](https://img.shields.io/badge/CI-GitHub_Actions-2088FF?style=flat&logo=githubactions&logoColor=white)
![Status](https://img.shields.io/badge/Status-Complete-success)
![Type](https://img.shields.io/badge/Type-Portfolio_Project-blue)

A Python ETL pipeline that extracts product and user data from the Fake Store API, reshapes it with pandas and loads it into PostgreSQL. It runs locally or in Docker, and its transformation logic is tested automatically on every push.

> **Source data:** the free [Fake Store API](https://fakestoreapi.com/) (`/products` and `/users`). Each run loads **20 products** and **10 users**, the amount the API returns. Selected fields are loaded into two tables, `products` and `users`.

---

etl-pipeline-python-postgresql/images/etl-architecture.png

## 🏗️ Architecture

| Stage | File | What it does |
|---|---|---|
| **Extract** | `ETL/extract.py` | Calls `/products` and `/users`, stops on an HTTP error, and turns each response into a pandas DataFrame |
| **Transform** | `ETL/transform.py` | Products: renames and selects five columns and converts price to a float. Users: flattens the nested name and address fields, then renames and selects eight columns |
| **Load** | `ETL/load.py` | Builds a SQLAlchemy engine from the `DB_*` environment variables and writes each DataFrame to PostgreSQL with `to_sql` |
| **Run** | `main.py` | Runs extract, transform and load for both datasets, and logs progress to the console and to `etl.log` |

---

## 💼 Business Value

Useful data often sits behind web APIs, where it cannot be filtered, joined or aggregated with the SQL tools most teams already use. Copying it by hand is slow and easy to get wrong. This project shows the standard fix: a small, repeatable pipeline that pulls the data, tidies it and stores it in a relational database.

**What the pipeline delivers**

- **One command, same result every time.** Running the pipeline refreshes both tables from the live API.
- **Analysis-ready tables.** Columns are renamed for clarity, prices are numeric, and nested name and address fields are flattened into ordinary columns.
- **Only the fields that are needed.** Everything else returned by the API is left out.
- **Portable setup.** Docker Compose starts the database and the pipeline together, so it runs the same way on any machine with Docker.
- **Protected transformation logic.** Unit tests run automatically on every push and pull request, so a broken change to the transformations is caught before it is merged.
- **Traceable runs.** Each step logs what it did and how many rows it handled.
- **A reusable pattern.** Swapping the API URL and the transformation rules adapts the same structure to other REST sources, such as a CRM, a payment provider or an internal service.

**Questions the loaded tables can answer**

| Business question | Table | Example decision |
|---|---|---|
| How is the catalogue spread across categories, and what does each cost on average? | `products` | Review pricing and range by category |
| Where are customers located? | `users` | Plan regional marketing or delivery coverage |
| Which customer details are held? | `users` | Check what personal data is stored before sharing it |

---

## 🗄️ Data Model

`DataFrame.to_sql()` creates the tables from the transformed data. The code defines no explicit SQL schema, primary keys, indexes or constraints. The types below are those pandas and SQLAlchemy are expected to produce, and the exact SQL types can vary with library versions.

**`products`**

| Column | Expected type | Source |
|---|---|---|
| `product_id` | BIGINT | API `id` |
| `product_name` | TEXT | API `title` |
| `product_price` | FLOAT | API `price`, converted to a float |
| `product_category` | TEXT | API `category` |
| `description` | TEXT | API `description` |

**`users`**

| Column | Expected type | Source |
|---|---|---|
| `user_id` | BIGINT | API `id` |
| `user_email` | TEXT | API `email` |
| `username` | TEXT | API `username` |
| `first_name` | TEXT | API `name.firstname` |
| `last_name` | TEXT | API `name.lastname` |
| `street` | TEXT | API `address.street` |
| `city` | TEXT | API `address.city` |
| `zipcode` | TEXT | API `address.zipcode` |

The API's product `rating` and the user fields not listed above, such as phone and geolocation, are not loaded.

---

## 🚀 Getting Started

### Option A: Docker (recommended)

**Requirements:** [Docker](https://www.docker.com/) with Docker Compose.

1. Create a file named `.env.docker` in the project root. It is excluded from Git and from the Docker image. These values match the database defined in `docker-compose.yml`:

   ```dotenv
   DB_HOST=db
   DB_PORT=5432
   DB_USER=etl_user
   DB_PASSWORD=etl_password
   DB_NAME=fake_store_db
   ```

2. Build and start everything:

   ```bash
   docker compose up --build
   ```

   Compose starts PostgreSQL, waits until it reports healthy, then runs the pipeline once. The `etl` container loads the data and exits, and the database keeps running. Press `Ctrl+C` to stop.

3. Check the result:

   ```bash
   docker exec -it etl-postgres psql -U etl_user -d fake_store_db -c "SELECT COUNT(*) FROM products;"
   ```

4. To rerun the pipeline against the running database:

   ```bash
   docker compose run --rm etl
   ```

5. To stop everything, use `docker compose down`. Add `-v` to also delete the stored data.

The database is also reachable from your machine on port **5433**.

### Option B: Run with local Python

**Requirements:** Python 3.12 (used by the Docker image and CI) and a PostgreSQL database you can write to.

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

Create a `.env` file in the project root, then run the pipeline:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_USER=your_postgres_user
DB_PASSWORD=your_password
DB_NAME=your_existing_database
```

```bash
python main.py
```

To use the Compose database without Docker for the pipeline itself, run `docker compose up -d db` and set `DB_HOST=localhost`, `DB_PORT=5433`, `DB_USER=etl_user`, `DB_PASSWORD=etl_password` and `DB_NAME=fake_store_db` in `.env`.

> **Caution:** every load uses `if_exists='replace'`, so an existing table named `products` or `users` is dropped and recreated. Use a disposable database if those tables hold data you want to keep.

---

## ⚙️ Configuration

| Variable | Purpose | Read from |
|---|---|---|
| `DB_HOST` | Database host (`db` inside Docker Compose, `localhost` otherwise) | `.env` or `.env.docker` |
| `DB_PORT` | Database port (`5432` inside Docker Compose) | `.env` or `.env.docker` |
| `DB_USER` | Database user | `.env` or `.env.docker` |
| `DB_PASSWORD` | Database password | `.env` or `.env.docker` |
| `DB_NAME` | Existing database to load into | `.env` or `.env.docker` |

Both files are listed in `.gitignore`, and `.dockerignore` keeps them out of the image. The credentials in `docker-compose.yml` are local development defaults only; use different values anywhere else.

---

## 🔎 Querying the Loaded Data

```sql
-- Products and average price by category
SELECT product_category,
       COUNT(*) AS products,
       ROUND(AVG(product_price)::numeric, 2) AS avg_price
FROM products
GROUP BY product_category
ORDER BY avg_price DESC;

-- Users by city
SELECT city, COUNT(*) AS users
FROM users
GROUP BY city
ORDER BY users DESC;
```

---

## ✅ Tests and Continuous Integration

```bash
python -m pytest -q
```

The two unit tests in `tests/test_transform.py` check the transformations with sample data: the product test checks column names, row count and that price is a float, and the user test checks the flattened name and address columns. They do not call the API or connect to PostgreSQL.

A GitHub Actions workflow (`.github/workflows/tests.yml`) installs `requirements.txt` on Python 3.12 and runs the tests on every push and pull request to `main`.

Every run also writes timestamped progress and errors to the console and to `etl.log`.

---

## 📁 Repository Structure

```text
etl-pipeline-python-postgresql/
├── .github/
│   └── workflows/
│       └── tests.yml          # Runs the tests on every push and pull request to main
├── ETL/
│   ├── extract.py             # Fetch products and users from the API
│   ├── transform.py           # Rename, select and flatten fields
│   └── load.py                # Write DataFrames to PostgreSQL
├── tests/
│   └── test_transform.py      # Unit tests for the transformations
├── images/
│   └── etl-architecture.png   # Architecture diagram used in this README
├── main.py                    # Runs the full pipeline
├── Dockerfile                 # Python 3.12 image for the pipeline
├── docker-compose.yml         # PostgreSQL 16 plus the pipeline
├── requirements.txt           # Python dependencies
├── .gitignore
├── .dockerignore
└── README.md
```

---

## ⚠️ Current Limitations

- **Failures can look like successes.** `main.py` logs an exception without re-raising it, so a failed run still exits with code 0. A scheduler, or the Docker container, will not see the failure.
- **No resilience on the API call.** There is no request timeout, retry policy, pagination or response validation.
- **Full reload every time.** Tables are replaced on each run. The load is not incremental and does not upsert.
- **No transaction across loads.** The two table loads are separate, so one can succeed while the other fails.
- **Configuration is read at import time,** and the database URL is built directly from the environment values, so a password with special characters would need URL-encoding.
- **Limited test coverage.** Only the transformations are tested. Extraction, loading and failure paths are not, and the CI workflow runs only these tests.
- **Dependencies are not pinned.** `requirements.txt` lists package names without versions, and test tools are installed in the same image as the pipeline.
- **No `.env.docker` template.** The file is required for Docker but is not committed, so its contents must be copied from this README.

---

## 🔭 Potential Enhancements

- Exit with a non-zero status when the pipeline fails.
- Add request timeouts, retries and response schema validation (for example with pydantic or pandera).
- Pin dependency versions, and keep test-only packages in a separate file.
- Add `.env.example` and `.env.docker.example` templates.
- Define the tables explicitly with primary keys, and load incrementally with upserts.
- Wrap both loads in one transaction so they succeed or fail together.
- Add an integration test that runs against a disposable PostgreSQL service in CI.
- Add the API's other endpoints, such as carts, and schedule the pipeline with cron or an orchestrator.

---

## 🛠️ Skills Demonstrated

| Category | Skills |
|---|---|
| **Python** | `requests`, `pandas`, SQLAlchemy, `python-dotenv`, logging, modular project layout |
| **Data engineering** | ETL design, flattening nested JSON, loading to a relational database |
| **PostgreSQL** | Loading with `to_sql`, querying loaded tables |
| **Docker** | Dockerfile, Docker Compose, health checks, service dependencies, named volumes |
| **Testing and CI** | `pytest` unit tests, GitHub Actions workflow |
| **Good practice** | Configuration through environment variables, secrets kept out of Git and out of the image |

---

## 👤 Author

**Riffansari** · [GitHub](https://github.com/riffansari)

<!-- Add your LinkedIn or email here -->

*This project uses a public demo API for portfolio and learning purposes.*
