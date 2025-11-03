"""
E-commerce Workflow Integration Test
====================================

End-to-end test for e-commerce data generation.
"""

import pytest
import tempfile
import os
import pandas as pd
from pathlib import Path


class TestEcommerceWorkflow:
    """Test complete e-commerce data generation workflow."""
    
    def test_basic_data_generation(self):
        """Test basic data generation without complex schema."""
        from faker import Faker
        
        fake = Faker()
        
        # Generate simple customer data
        customers = []
        for _ in range(100):
            customers.append({
                'id': fake.uuid4(),
                'name': fake.name(),
                'email': fake.email(),
                'phone': fake.phone_number(),
                'created_at': fake.date_time_this_year(),
            })
        
        # Verify data
        assert len(customers) == 100
        assert all('id' in c for c in customers)
        assert all('name' in c for c in customers)
        assert all('email' in c for c in customers)
    
    def test_generate_products(self):
        """Test product data generation."""
        from faker import Faker
        
        fake = Faker()
        
        products = []
        for _ in range(50):
            products.append({
                'id': fake.uuid4(),
                'sku': fake.bothify(text='???-########'),
                'name': fake.catch_phrase(),
                'price': fake.pydecimal(left_digits=3, right_digits=2, positive=True),
                'stock': fake.random_int(min=0, max=1000),
            })
        
        assert len(products) == 50
        assert all('price' in p for p in products)
        assert all('stock' in p for p in products)
    
    def test_generate_orders_with_relationships(self):
        """Test order generation with customer relationships."""
        from faker import Faker
        
        fake = Faker()
        
        # Generate customers first
        customers = []
        for _ in range(100):
            customers.append({
                'id': fake.uuid4(),
                'name': fake.name(),
                'email': fake.email(),
            })
        
        customer_ids = [c['id'] for c in customers]
        
        # Generate orders with foreign keys
        orders = []
        for _ in range(200):
            orders.append({
                'id': fake.uuid4(),
                'customer_id': fake.random_element(elements=customer_ids),
                'order_date': fake.date_time_this_month(),
                'total_amount': fake.pydecimal(left_digits=4, right_digits=2, positive=True),
                'status': fake.random_element(elements=['pending', 'processing', 'shipped', 'delivered']),
            })
        
        # Verify relationships
        assert len(orders) == 200
        order_customer_ids = {o['customer_id'] for o in orders}
        assert order_customer_ids.issubset(set(customer_ids))
    
    def test_export_to_csv(self):
        """Test exporting data to CSV."""
        from faker import Faker
        
        fake = Faker()
        
        # Generate products
        products = []
        for _ in range(50):
            products.append({
                'id': fake.uuid4(),
                'name': fake.catch_phrase(),
                'price': fake.pydecimal(left_digits=3, right_digits=2, positive=True),
            })
        
        with tempfile.TemporaryDirectory() as tmpdir:
            # Export to CSV
            csv_path = Path(tmpdir) / 'products.csv'
            df = pd.DataFrame(products)
            df.to_csv(csv_path, index=False)
            
            assert csv_path.exists()
            
            # Verify data
            loaded_df = pd.read_csv(csv_path)
            assert len(loaded_df) == 50
    
    def test_export_to_json(self):
        """Test exporting data to JSON."""
        from faker import Faker
        import json
        
        fake = Faker()
        
        # Generate products
        products = []
        for _ in range(50):
            products.append({
                'id': fake.uuid4(),
                'name': fake.catch_phrase(),
                'price': str(fake.pydecimal(left_digits=3, right_digits=2, positive=True)),
            })
        
        with tempfile.TemporaryDirectory() as tmpdir:
            # Export to JSON
            json_path = Path(tmpdir) / 'products.json'
            with open(json_path, 'w') as f:
                json.dump(products, f, indent=2)
            
            assert json_path.exists()
            
            # Verify data
            with open(json_path, 'r') as f:
                loaded_data = json.load(f)
            assert len(loaded_data) == 50
    
    def test_export_to_dataframe(self):
        """Test exporting data to pandas DataFrame."""
        from faker import Faker
        
        fake = Faker()
        
        # Generate products
        products = []
        for _ in range(50):
            products.append({
                'id': fake.uuid4(),
                'name': fake.catch_phrase(),
                'price': fake.pydecimal(left_digits=3, right_digits=2, positive=True),
            })
        
        # Convert to DataFrame
        df = pd.DataFrame(products)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 50
        assert list(df.columns) == ['id', 'name', 'price']
    
    def test_full_ecommerce_workflow(self):
        """Test complete e-commerce workflow with all entities."""
        from faker import Faker
        
        fake = Faker()
        
        # Generate customers
        customers = []
        for _ in range(100):
            customers.append({
                'id': fake.uuid4(),
                'name': fake.name(),
                'email': fake.email(),
                'phone': fake.phone_number(),
                'created_at': fake.date_time_this_year(),
            })
        
        customer_ids = [c['id'] for c in customers]
        
        # Generate products
        products = []
        for _ in range(50):
            products.append({
                'id': fake.uuid4(),
                'sku': fake.bothify(text='???-########'),
                'name': fake.catch_phrase(),
                'price': fake.pydecimal(left_digits=3, right_digits=2, positive=True),
                'stock': fake.random_int(min=0, max=1000),
            })
        
        product_ids = [p['id'] for p in products]
        
        # Generate orders
        orders = []
        for _ in range(200):
            orders.append({
                'id': fake.uuid4(),
                'customer_id': fake.random_element(elements=customer_ids),
                'order_date': fake.date_time_this_month(),
                'total_amount': fake.pydecimal(left_digits=4, right_digits=2, positive=True),
                'status': fake.random_element(elements=['pending', 'processing', 'shipped', 'delivered']),
            })
        
        order_ids = [o['id'] for o in orders]
        
        # Generate order items
        order_items = []
        for _ in range(500):
            order_items.append({
                'id': fake.uuid4(),
                'order_id': fake.random_element(elements=order_ids),
                'product_id': fake.random_element(elements=product_ids),
                'quantity': fake.random_int(min=1, max=10),
                'price': fake.pydecimal(left_digits=3, right_digits=2, positive=True),
            })
        
        # Verify data integrity
        assert len(customers) == 100
        assert len(products) == 50
        assert len(orders) == 200
        assert len(order_items) == 500
        
        # Verify relationships
        order_customer_ids = {o['customer_id'] for o in orders}
        assert order_customer_ids.issubset(set(customer_ids))
        
        item_order_ids = {i['order_id'] for i in order_items}
        assert item_order_ids.issubset(set(order_ids))
        
        item_product_ids = {i['product_id'] for i in order_items}
        assert item_product_ids.issubset(set(product_ids))
    
    def test_export_multiple_tables(self):
        """Test exporting multiple tables to different formats."""
        from faker import Faker
        
        fake = Faker()
        
        # Generate data
        customers = [{'id': fake.uuid4(), 'name': fake.name()} for _ in range(50)]
        products = [{'id': fake.uuid4(), 'name': fake.catch_phrase()} for _ in range(30)]
        
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            
            # Export customers to CSV
            customers_df = pd.DataFrame(customers)
            customers_df.to_csv(tmpdir / 'customers.csv', index=False)
            
            # Export products to JSON
            import json
            with open(tmpdir / 'products.json', 'w') as f:
                json.dump(products, f)
            
            # Verify files
            assert (tmpdir / 'customers.csv').exists()
            assert (tmpdir / 'products.json').exists()
            
            # Verify content
            loaded_customers = pd.read_csv(tmpdir / 'customers.csv')
            assert len(loaded_customers) == 50
            
            with open(tmpdir / 'products.json', 'r') as f:
                loaded_products = json.load(f)
            assert len(loaded_products) == 30


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
