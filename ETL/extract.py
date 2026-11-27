import pandas as pd
import requests
import logging

base_url = 'https://fakestoreapi.com'

def extract_product():
    logging.info("Extracting products from API...")

    url = f'{base_url}/products'
    response = requests.get(url)
    response.raise_for_status()

    data = response.json()
    product_df = pd.DataFrame(data)

    logging.info(f"Successfully extracted {len(product_df)} products")

    return product_df


def extract_users():
    logging.info("Extracting users from API...")

    url = f'{base_url}/users'
    response = requests.get(url)
    response.raise_for_status()

    data = response.json()
    users_df = pd.DataFrame(data)

    logging.info(f"Successfully extracted {len(users_df)} users")

    return users_df
