"""
Schema Validation Tests
=======================

Test schema validation and data generation with Faker.
Simulates schema-based generation since Faker doesn't have built-in schemas.
"""

import pytest
from faker import Faker
from typing import Dict, Any, List


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def fake():
    """Create Faker instance."""
    return Faker()


# ============================================================================
# SIMPLE SCHEMA GENERATOR (FOR TESTING)
# ============================================================================

class SimpleSchemaGenerator:
    """Simple schema generator for testing purposes."""
    
    def __init__(self, fake: Faker):
        self.fake = fake
    
    def generate_field(self, field_def: Any) -> Any:
        """Generate a single field based on definition."""
        # Handle string shorthand
        if isinstance(field_def, str):
            method_name = field_def
            return getattr(self.fake, method_name)()
        
        # Handle dict definition
        if isinstance(field_def, dict):
            field_type = field_def.get('type')
            if not field_type:
                raise ValueError("Missing 'type' in field definition")
            
            # Handle parameters
            params = {k: v for k, v in field_def.items() if k != 'type'}
            
            # Check if method exists
            if not hasattr(self.fake, field_type):
                raise AttributeError(f"Invalid provider type: {field_type}")
            
            try:
                return getattr(self.fake, field_type)(**params)
            except TypeError as e:
                raise TypeError(f"Invalid parameters for {field_type}: {e}")
        
        return None
    
    def generate_row(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a single row from schema."""
        row = {}
        for field_name, field_def in schema.items():
            row[field_name] = self.generate_field(field_def)
        return row
    
    def generate(self, schema: Dict[str, Dict], rows: int) -> Dict[str, List[Dict]]:
        """Generate multiple rows for multiple tables."""
        result = {}
        for table_name, table_schema in schema.items():
            table_rows = int(rows.get(table_name, rows) if isinstance(rows, dict) else rows)
            result[table_name] = [self.generate_row(table_schema) for _ in range(table_rows)]
        return result


@pytest.fixture
def generator(fake):
    """Create schema generator."""
    return SimpleSchemaGenerator(fake)


# ============================================================================
# SCHEMA VALIDATION TESTS
# ============================================================================

class TestSchemaValidation:
    """Test schema validation logic."""
    
    def test_valid_schema(self, generator):
        """Test valid schema is accepted."""
        schema = {
            'users': {
                'id': 'uuid4',
                'name': 'name',
                'email': 'email',
            }
        }
        
        result = generator.generate(schema, 10)
        assert len(result['users']) == 10
        assert all('id' in user for user in result['users'])
        assert all('name' in user for user in result['users'])
        assert all('email' in user for user in result['users'])
    
    def test_invalid_provider_type(self, generator):
        """Test invalid provider type raises error."""
        schema = {
            'users': {
                'id': 'invalid_provider_xyz',
            }
        }
        
        with pytest.raises((AttributeError, Exception)):
            generator.generate(schema, 10)
    
    def test_missing_type_field(self, generator):
        """Test missing type field raises error."""
        schema = {
            'users': {
                'id': {'no_type_field': 'uuid4'},
            }
        }
        
        with pytest.raises((ValueError, KeyError)):
            generator.generate(schema, 10)
    
    def test_invalid_parameter(self, generator):
        """Test invalid parameter raises error."""
        schema = {
            'users': {
                'age': {'type': 'random_int', 'invalid_param': 100},
            }
        }
        
        with pytest.raises(TypeError):
            generator.generate(schema, 10)
    
    def test_string_shorthand(self, generator):
        """Test string shorthand for providers."""
        schema = {
            'users': {
                'name': 'name',
                'email': 'email',
                'phone': 'phone_number',
            }
        }
        
        result = generator.generate(schema, 10)
        assert len(result['users']) == 10
        assert all('name' in user for user in result['users'])
        assert all(isinstance(user['name'], str) for user in result['users'])


# ============================================================================
# SCHEMA TYPES TESTS
# ============================================================================

class TestSchemaTypes:
    """Test different schema type definitions."""
    
    def test_dict_with_args(self, generator):
        """Test dict format with arguments."""
        schema = {
            'users': {
                'age': {'type': 'random_int', 'min': 25, 'max': 65},
            }
        }
        
        result = generator.generate(schema, 100)
        ages = [user['age'] for user in result['users']]
        
        assert all(25 <= age <= 65 for age in ages), "All ages should be in range [25, 65]"
    
    def test_multiple_field_types(self, fake):
        """Test multiple field types."""
        # UUID
        uuid_val = fake.uuid4()
        assert isinstance(uuid_val, str)
        assert len(uuid_val) == 36  # UUID format
        
        # Name
        name_val = fake.name()
        assert isinstance(name_val, str)
        assert len(name_val) > 0
        
        # Email
        email_val = fake.email()
        assert isinstance(email_val, str)
        assert '@' in email_val
        
        # Random int
        int_val = fake.random_int(min=0, max=100)
        assert isinstance(int_val, int)
        assert 0 <= int_val <= 100
    
    def test_decimal_fields(self, fake):
        """Test decimal field generation."""
        from decimal import Decimal
        
        for _ in range(20):
            value = fake.pydecimal(left_digits=3, right_digits=2, positive=True)
            assert isinstance(value, Decimal)
            assert value >= 0


# ============================================================================
# SCHEMA GENERATION TESTS
# ============================================================================

class TestSchemaGeneration:
    """Test data generation from schemas."""
    
    def test_row_count(self, generator):
        """Test correct number of rows generated."""
        schema = {'users': {'id': 'uuid4'}}
        
        for row_count in [1, 10, 100]:
            result = generator.generate(schema, row_count)
            assert len(result['users']) == row_count, f"Should generate {row_count} rows"
    
    def test_multiple_tables(self, generator):
        """Test generation with multiple tables."""
        schema = {
            'users': {'id': 'uuid4', 'name': 'name'},
            'products': {'id': 'uuid4', 'title': 'catch_phrase'},
        }
        
        result = generator.generate(schema, {'users': 10, 'products': 20})
        
        assert len(result['users']) == 10, "Should have 10 users"
        assert len(result['products']) == 20, "Should have 20 products"
    
    def test_reproducible_with_seed(self):
        """Test generation is reproducible with seed."""
        Faker.seed(42)
        fake1 = Faker()
        result1 = [fake1.name() for _ in range(10)]
        
        Faker.seed(42)
        fake2 = Faker()
        result2 = [fake2.name() for _ in range(10)]
        
        assert result1 == result2, "Same seed should produce identical data"
    
    def test_consistent_data_types(self, generator):
        """Test that data types are consistent."""
        schema = {
            'data': {
                'id': 'uuid4',
                'age': {'type': 'random_int', 'min': 0, 'max': 100},
                'name': 'name',
            }
        }
        
        result = generator.generate(schema, 50)
        
        for row in result['data']:
            assert isinstance(row['id'], str)
            assert isinstance(row['age'], int)
            assert isinstance(row['name'], str)


# ============================================================================
# COMPLEX SCHEMA TESTS
# ============================================================================

class TestComplexSchemas:
    """Test complex schema scenarios."""
    
    def test_all_common_providers(self, fake):
        """Test common Faker providers work correctly."""
        providers = {
            'uuid4': fake.uuid4,
            'name': fake.name,
            'email': fake.email,
            'phone_number': fake.phone_number,
            'address': fake.address,
            'city': fake.city,
            'country': fake.country,
            'company': fake.company,
            'catch_phrase': fake.catch_phrase,
            'text': lambda: fake.text(max_nb_chars=100),
        }
        
        for provider_name, provider_func in providers.items():
            value = provider_func()
            assert value is not None, f"{provider_name} should generate value"
            assert len(str(value)) > 0, f"{provider_name} should not be empty"
    
    def test_multiple_tables_with_relationships(self, fake):
        """Test multiple tables with simulated relationships."""
        # Generate users first
        users = [{'id': fake.uuid4(), 'name': fake.name()} for _ in range(10)]
        user_ids = [u['id'] for u in users]
        
        # Generate orders referencing users
        orders = []
        for _ in range(50):
            orders.append({
                'id': fake.uuid4(),
                'user_id': fake.random_element(elements=user_ids),
                'amount': fake.pydecimal(left_digits=3, right_digits=2, positive=True),
            })
        
        # Verify relationships
        order_user_ids = {o['user_id'] for o in orders}
        assert order_user_ids.issubset(set(user_ids)), "All order user_ids should reference existing users"
    
    def test_large_dataset_generation(self, generator):
        """Test generating large datasets."""
        schema = {
            'users': {
                'id': 'uuid4',
                'name': 'name',
                'email': 'email',
            }
        }
        
        result = generator.generate(schema, 1000)
        assert len(result['users']) == 1000, "Should generate 1000 rows"
        
        # Check uniqueness of IDs
        ids = [u['id'] for u in result['users']]
        assert len(ids) == len(set(ids)), "All IDs should be unique"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
