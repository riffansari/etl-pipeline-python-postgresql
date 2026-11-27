import pandas as pd
from ETL.transform import transform_product


def test_transform_product():

    input_data = pd.DataFrame({
        'id': [1, 2],
        'title': ['Product A', 'Product B'],
        'price': [10, 20],
        'category': ['electronics', 'clothing'],
        'description': ['Description A', 'Description B']
    })

    result = transform_product(input_data)

    assert list(result.columns) == [
        'product_id',
        'product_name',
        'product_price',
        'product_category',
        'description'
    ]

    assert len(result) == 2
    assert result['product_price'].dtype == 'float64'


from ETL.transform import transform_users


def test_transform_users():

    input_data = pd.DataFrame({
        'id': [1],
        'email': ['test@example.com'],
        'username': ['testuser'],
        'name': [{'firstname': 'John', 'lastname': 'Doe'}],
        'address': [{
            'street': 'Main Street',
            'city': 'London',
            'zipcode': '12345'
        }]
    })

    result = transform_users(input_data)

    assert list(result.columns) == [
        'user_id',
        'user_email',
        'username',
        'first_name',
        'last_name',
        'street',
        'city',
        'zipcode'
    ]

    assert result.iloc[0]['first_name'] == 'John'
    assert result.iloc[0]['last_name'] == 'Doe'
    assert result.iloc[0]['city'] == 'London'