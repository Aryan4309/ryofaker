"""
Pytest Configuration for RyoFaker Tests
========================================

Shared fixtures and configuration for all tests.
"""

import pytest
from ryofaker import RyoFaker


@pytest.fixture
def rf():
    """RyoFaker instance fixture."""
    return RyoFaker()


@pytest.fixture
def rf_seeded():
    """Seeded RyoFaker instance for reproducible tests."""
    faker = RyoFaker()
    faker.seed_instance(42)
    return faker


@pytest.fixture
def sample_schema():
    """Sample schema for testing."""
    return {
        'users': {
            'id': {'type': 'uuid4'},
            'name': {'type': 'name'},
            'email': {'type': 'email'},
            'age': {'type': 'random_int', 'min': 18, 'max': 80},
            'created_at': {'type': 'date_time_this_year'},
        }
    }


@pytest.fixture
def sample_relationships():
    """Sample relationships for testing."""
    return {
        'users->orders': {
            'type': 'one_to_many',
            'foreign_key': 'user_id',
        },
        'orders->products': {
            'type': 'many_to_many',
            'through': 'order_items',
        }
    }
