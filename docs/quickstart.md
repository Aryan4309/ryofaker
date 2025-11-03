
# Quick Start Guide

Get started with RyoFaker in 5 minutes!

## Installation

pip install ryofaker



## Basic Usage

### 1. Simple Data Generation

from ryofaker import RyoFaker

rf = RyoFaker()

Generate basic data
print(rf.name()) # "John Smith"
print(rf.email()) # "john.smith@example.com"
print(rf.phone_number()) # "+1-555-123-4567"
print(rf.address()) # "123 Main St, Anytown, CA 12345"



### 2. Seeded Generation (Reproducible)

rf = RyoFaker()
rf.seed_instance(42)

Same seed = same results
print(rf.name()) # Always returns same name with seed 42



### 3. Localized Data

US locale
rf_us = RyoFaker('en_US')
print(rf_us.name()) # American name

Indian locale
rf_in = RyoFaker('en_IN')
print(rf_in.name()) # Indian name



### 4. Bulk Generation

Generate 1000 users
users = []
for i in range(1000):
user = {
'id': i + 1,
'name': rf.name(),
'email': rf.email(),
'age': rf.random_int(18, 80)
}
users.append(user)



## Schema-Driven Generation

### Simple Schema

schema = {
'users': {
'id': 'uuid4',
'name': 'name',
'email': 'email',
'age': {'type': 'random_int', 'min': 18, 'max': 80}
}
}

result = rf.generate_from_schema(schema, rows=100)
print(f"Generated {len(result['users'])} users")



### Multi-Table with Relationships

schema = {
'customers': {
'id': 'uuid4',
'name': 'name',
'email': 'email'
},
'orders': {
'id': 'uuid4',
'customer_id': {'type': 'foreign_key', 'references': 'customers.id'},
'amount': {'type': 'pydecimal', 'left_digits': 4, 'right_digits': 2}
}
}

result = rf.generate_from_schema(schema, rows={
'customers': 50,
'orders': 200
})



## Export to Files

### DataFrame

Generate as pandas DataFrame
result = rf.generate_from_schema(schema, rows=1000, output='dataframe')
df = result['users']
print(df.head())



### CSV

rf.generate_from_schema(
schema,
rows=1000,
output='csv',
file_path='users.csv'
)



### JSON

rf.generate_from_schema(
schema,
rows=1000,
output='json',
file_path='users.json'
)



## Enterprise Providers

### Indian Identity

print(rf.pan()) # ABCDE1234F
print(rf.aadhaar()) # 1234 5678 9012
print(rf.gstin()) # 27ABCDE1234F1Z5
print(rf.ifsc()) # SBIN0001234



### Telecom

print(rf.imei()) # 123456789012345
print(rf.imsi()) # 404011234567890



### Healthcare

print(rf.mrn()) # MRN123456789
print(rf.npi()) # 1234567893
print(rf.icd10_code()) # E11.9



## Next Steps

- Read the [API Reference](api/) for complete documentation
- Check out [Examples](../examples/) for real-world use cases
- Learn about [Schema Syntax](api/schema.md) for advanced schemas
- Explore [Testing Utilities](api/testing.md) for QA workflows

## CLI Usage

Generate data from schema file
ryofaker generate schema.json --rows 1000 --output data.csv

Generate with specific locale
ryofaker generate schema.json --locale en_IN --rows 500

Generate with seed
ryofaker generate schema.json --seed 42 --rows 100



## Common Patterns

### Generate Test Users

def generate_test_users(count=100):
rf = RyoFaker()
rf.seed_instance(42) # Reproducible


return [{
    'id': i + 1,
    'name': rf.name(),
    'email': rf.email(),
    'phone': rf.phone_number(),
    'age': rf.random_int(18, 80),
    'created_at': rf.date_time_this_year()
} for i in range(count)]


### Generate E-commerce Data

schema = {
'products': {
'id': 'uuid4',
'name': 'catch_phrase',
'price': {'type': 'pydecimal', 'left_digits': 3, 'right_digits': 2},
'stock': {'type': 'random_int', 'min': 0, 'max': 1000}
},
'customers': {
'id': 'uuid4',
'name': 'name',
'email': 'email'
},
'orders': {
'id': 'uuid4',
'customer_id': {'type': 'foreign_key', 'references': 'customers.id'},
'product_id': {'type': 'foreign_key', 'references': 'products.id'},
'quantity': {'type': 'random_int', 'min': 1, 'max': 10}
}
}

data = rf.generate_from_schema(schema, rows={
'products': 100,
'customers': 200,
'orders': 500
})



## Troubleshooting

### Import Error

If you get import errors, ensure you installed ryofaker:
pip install ryofaker



### Missing Dependencies

For pandas/parquet support:
pip install pandas pyarrow

For all features:
pip install ryofaker[all]



### Reproducibility Issues

Always set seed before generating:
rf = RyoFaker()
rf.seed_instance(42)
data = rf.generate_from_schema(schema, rows=100)



## Help & Support

- [Documentation](index.md)
- [GitHub Issues](https://github.com/yourusername/ryofaker/issues)
- [Examples](../examples/)
