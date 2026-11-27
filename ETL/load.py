from sqlalchemy import create_engine
import logging


host = 'localhost'
port = 5432
user = 'postgres'
password = 'Riffa1234'
db_name = 'fake_store_db'

def load_to_postgres(df, table_name):
    logging.info(f"Loading data into PostgreSQL table: {table_name}")

    engine = create_engine(f'postgresql://{user}:{password}@{host}:{port}/{db_name}')

    df.to_sql(
        table_name,
        engine,
        if_exists='replace',
        index=False
    )

    logging.info(f"Successfully loaded {len(df)} records into {table_name}")

