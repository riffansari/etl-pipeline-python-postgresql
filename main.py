import logging

from ETL.extract import extract_product, extract_users
from ETL.transform import transform_product, transform_users
from ETL.load import load_to_postgres


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('etl.log'),
        logging.StreamHandler()
    ]
)

def run_pipeline():
    try:
        logging.info("Starting ETL pipeline...")

        product_df = extract_product()
        user_df = extract_users()

        logging.info("Starting transformation...")

        product_df = transform_product(product_df)
        user_df = transform_users(user_df)

        logging.info("Loading to PostgreSQL...")

        load_to_postgres(product_df, 'products')
        load_to_postgres(user_df, 'users')

        logging.info("ETL pipeline completed successfully!")

    except Exception:
        logging.exception("ETL pipeline failed!")

if __name__ == '__main__':
    run_pipeline()