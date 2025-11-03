# RyoFaker Documentation

Welcome to RyoFaker - an enterprise-grade fake data generation library with advanced features.

## What is RyoFaker?

RyoFaker is a powerful Python library for generating realistic fake data for testing, development, and data analysis. Built on top of Faker, it adds enterprise features including:

- 🎯 **Schema-driven generation** - Define complex data models with relationships
- 🔗 **Foreign key relationships** - Maintain referential integrity across tables
- 🌍 **Multi-locale support** - Generate data in 50+ languages
- 📊 **Multiple output formats** - DataFrame, CSV, Parquet, JSON, SQL
- 🏢 **Enterprise providers** - Indian identity, telecom, healthcare, banking
- 🧪 **Testing utilities** - Edge cases, stress testing, regression datasets
- 🎲 **Reproducible data** - Seed management for consistent results

## Quick Links

- [Quick Start Guide](quickstart.md) - Get started in 5 minutes
- [API Reference](api/) - Complete API documentation
- [Examples](../examples/) - Code examples and use cases
- [GitHub](https://github.com/yourusername/ryofaker) - Source code

## Installation

Basic installation
pip install ryofaker

With all extras
pip install ryofaker[all]

Development installation
pip install -e ".[dev]"



## Quick Example

from ryofaker import RyoFaker

Create instance
rf = RyoFaker()

Generate simple data
print(rf.name()) # "John Smith"
print(rf.email()) # "john.smith@example.com"

Schema-driven generation
schema = {
'users': {
'id': 'uuid4',
'name': 'name',
'email': 'email',
'age': {'type': 'random_int', 'min': 18, 'max': 80}
}
}

data = rf.generate_from_schema(schema, rows=1000)



## Key Features

### Schema-Driven Generation

Define complex multi-table schemas with relationships:

schema = {
'customers': {
'id': 'uuid4',
'name': 'name',
'email': 'email'
},
'orders': {
'id': 'uuid4',
'customer_id': {'type': 'foreign_key', 'references': 'customers.id'},
'total': 'pydecimal'
}
}

data = rf.generate_from_schema(schema, rows={'customers': 100, 'orders': 500})



### Enterprise Providers

Generate industry-specific identifiers:

Indian identity documents
rf.pan() # ABCDE1234F
rf.aadhaar() # 1234 5678 9012
rf.gstin() # 27ABCDE1234F1Z5
rf.ifsc() # SBIN0001234

Telecom
rf.imei() # 123456789012345
rf.imsi() # 404011234567890

Healthcare
rf.mrn() # MRN123456789
rf.npi() # 1234567893
rf.icd10_code() # E11.9



### Multiple Output Formats

DataFrame
df = rf.generate_from_schema(schema, rows=1000, output='dataframe')

CSV
rf.generate_from_schema(schema, rows=1000, output='csv', file_path='data.csv')

Parquet
rf.generate_from_schema(schema, rows=1000, output='parquet', file_path='data.parquet')

JSON
rf.generate_from_schema(schema, rows=1000, output='json', file_path='data.json')



## Use Cases

### Testing & QA

Edge cases
rf.max_varchar(255) # Maximum length strings
rf.sql_injection() # SQL injection test strings
rf.xss_payload() # XSS attack payloads
rf.unicode_emoji() # Unicode edge cases



### Load Testing

Generate large datasets
rf.large_text(size_mb=10) # 10MB text blob
rf.deep_json(depth=100) # Deeply nested JSON
rf.stress_dataset(rows=100000) # 100K row dataset



### Regression Testing

Reproducible test data
rf.seed_instance(42)
data = rf.regression_dataset('user_profile', seed=12345)



## Integrations

### Pytest

conftest.py
pytest_plugins = ['ryofaker.contrib.pytest.plugin']

test_example.py
def test_user_creation(ryofaker):
user = {'name': ryofaker.name(), 'email': ryofaker.email()}
assert create_user(user)



### Jupyter

Load magic commands
%load_ext ryofaker.contrib.jupyter.magic

Generate data
%ryofaker name
%ryofaker email

Bulk generation
%%ryofaker users 100 --format=dataframe
name: name
email: email
age: random_int min=18 max=80



## Documentation Structure

docs/
├── index.md # This file
├── quickstart.md # Getting started guide
├── api/ # API documentation
│ ├── core.md # Core classes
│ ├── providers.md # Provider reference
│ ├── schema.md # Schema syntax
│ └── emitters.md # Output formats
├── guides/ # How-to guides
│ ├── relationships.md
│ ├── testing.md
│ └── performance.md
└── examples/ # Code examples



## Community

- **GitHub Issues**: Report bugs and request features
- **Discussions**: Ask questions and share ideas
- **Contributing**: See CONTRIBUTING.md

## License

MIT License - See LICENSE file for details