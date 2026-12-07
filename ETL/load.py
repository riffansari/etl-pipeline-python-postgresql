from sqlalchemy import create_engine
from dotenv import load_dotenv
import logging
import os

load_dotenv()

host = os.getenv('DB_HOST')
port = os.getenv('DB_PORT')
user = os.getenv('DB_USER')
password = os.getenv('DB_PASSWORD')
db_name = os.getenv('DB_NAME')

def load_to_postgres(df, table_name):
    logging.info(f"Loading data into PostgreSQL table: {table_name}")

    engine = create_engine(f'postgresql+psycopg2://{user}:{password}@{host}:{port}/{db_name}')

    df.to_sql(
        table_name,
        engine,
        if_exists='replace',
        index=False
    )

    logging.info(f"Successfully loaded {len(df)} records into {table_name}")
