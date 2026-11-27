from ETL.extract import extract_product, extract_users
from ETL.transform import transform_product, transform_users
from ETL.load import load_to_postgres

def run_pipeline():
    try:
        print("Starting ETL pipeline...")

        product_df = extract_product()
        user_df = extract_users()

        print('Starting transformation...')

        product_df = transform_product(product_df)
        user_df = transform_users(user_df)

        print('Loading to postgres...')

        load_to_postgres(product_df, 'products')
        load_to_postgres(user_df, 'users')

        print('ETL pipeline completed successfully!')

    except Exception as e:
        print(f"ETL pipeline failed: {e}")

if __name__ == '__main__':
    run_pipeline()