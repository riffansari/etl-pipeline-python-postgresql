import pandas as pd
import logging

def transform_product(product_df):
    logging.info("Starting product transformation...")

    df = product_df.copy()

    df = df.rename(columns={
        'id': 'product_id',
        'title': 'product_name',
        'price': 'product_price',
        'category': 'product_category',
        'description': 'description'
    })

    df = df[['product_id', 'product_name', 'product_price', 'product_category', 'description']]

    df['product_price'] = df['product_price'].astype(float)

    logging.info(f"Successfully transformed {len(df)} products")

    return df

def transform_users(users_df):
    logging.info("Starting user transformation...")

    df = users_df.copy()

    df['first_name'] = df['name'].apply(lambda x: x['firstname'])
    df['last_name'] = df['name'].apply(lambda x: x['lastname'])

    df['street'] = df['address'].apply(lambda x: x['street'])
    df['city'] = df['address'].apply(lambda x: x['city'])
    df['zipcode'] = df['address'].apply(lambda x: x['zipcode'])

    df = df.rename(columns={
        'id': 'user_id',
        'email': 'user_email',
        'username': 'username'
    })

    df = df[['user_id', 'user_email', 'username', 'first_name', 'last_name', 'street', 'city', 'zipcode']]

    logging.info(f"Successfully transformed {len(df)} users")

    return df
