"""
Pytest Plugin for RyoFaker
==========================

Provides pytest fixtures for data generation in tests.

Installation:
    Add to conftest.py:
    
    pytest_plugins = ['ryofaker.contrib.pytest.plugin']

Usage:
    def test_user_creation(ryofaker):
        user_data = {
            'name': ryofaker.name(),
            'email': ryofaker.email(),
            'age': ryofaker.random_int(18, 80),
        }
        assert create_user(user_data)
"""

import pytest
from ryofaker import RyoFaker


@pytest.fixture(scope='function')
def ryofaker():
    """
    RyoFaker instance fixture.
    
    Scope: function (new instance per test)
    
    Example:
        def test_name_generation(ryofaker):
            name = ryofaker.name()
            assert isinstance(name, str)
            assert len(name) > 0
    """
    return RyoFaker()


@pytest.fixture(scope='function')
def ryofaker_seed(request):
    """
    Seeded RyoFaker instance for reproducible tests.
    
    Scope: function
    
    Usage:
        @pytest.mark.parametrize('seed', [42, 123, 456])
        def test_reproducible(ryofaker_seed, seed):
            name = ryofaker_seed.name()
            # Same seed produces same result
    
    Or use pytest.ini:
        [pytest]
        ryofaker_seed = 42
    """
    # Get seed from marker or config
    marker = request.node.get_closest_marker('ryofaker_seed')
    if marker:
        seed = marker.args[0]
    else:
        seed = request.config.getini('ryofaker_seed') or 0
        seed = int(seed)
    
    rf = RyoFaker()
    rf.seed_instance(seed)
    return rf


@pytest.fixture(scope='function')
def ryofaker_locale(request):
    """
    Locale-specific RyoFaker instance.
    
    Scope: function
    
    Usage:
        @pytest.mark.ryofaker_locale('en_IN')
        def test_indian_data(ryofaker_locale):
            name = ryofaker_locale.name()  # Indian name
            assert name
    """
    # Get locale from marker
    marker = request.node.get_closest_marker('ryofaker_locale')
    if marker:
        locale = marker.args[0]
    else:
        locale = 'en_US'
    
    return RyoFaker(locale=locale)


@pytest.fixture(scope='session')
def ryofaker_session():
    """
    Session-scoped RyoFaker instance (shared across tests).
    
    Scope: session
    
    Use for performance when test isolation isn't critical.
    
    Example:
        def test_fast_generation(ryofaker_session):
            # Reuses same instance across all tests
            name = ryofaker_session.name()
    """
    return RyoFaker()


@pytest.fixture
def ryofaker_factory():
    """
    Factory fixture for creating multiple RyoFaker instances.
    
    Example:
        def test_multiple_locales(ryofaker_factory):
            rf_us = ryofaker_factory('en_US')
            rf_in = ryofaker_factory('en_IN')
            
            assert rf_us.name() != rf_in.name()
    """
    def _factory(locale='en_US', seed=None):
        rf = RyoFaker(locale=locale)
        if seed is not None:
            rf.seed_instance(seed)
        return rf
    
    return _factory


@pytest.fixture
def ryofaker_bulk():
    """
    Bulk data generation fixture.
    
    Example:
        def test_bulk_users(ryofaker_bulk):
            users = ryofaker_bulk.generate(100, {
                'name': 'name',
                'email': 'email',
                'age': {'provider': 'random_int', 'args': {'min': 18, 'max': 80}},
            })
            assert len(users) == 100
    """
    class BulkGenerator:
        def __init__(self):
            self.rf = RyoFaker()
        
        def generate(self, count, schema):
            """Generate bulk data from schema."""
            data = []
            for _ in range(count):
                row = {}
                for col_name, col_spec in schema.items():
                    if isinstance(col_spec, str):
                        provider = getattr(self.rf, col_spec)
                        row[col_name] = provider()
                    elif isinstance(col_spec, dict):
                        provider_name = col_spec.get('provider', col_spec.get('type'))
                        args = col_spec.get('args', {})
                        provider = getattr(self.rf, provider_name)
                        row[col_name] = provider(**args)
                data.append(row)
            return data
    
    return BulkGenerator()


# Pytest hooks
def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line(
        "markers",
        "ryofaker_seed(seed): Set seed for RyoFaker fixture"
    )
    config.addinivalue_line(
        "markers",
        "ryofaker_locale(locale): Set locale for RyoFaker fixture"
    )


def pytest_addoption(parser):
    """Add command-line options."""
    group = parser.getgroup('ryofaker')
    group.addoption(
        '--ryofaker-seed',
        action='store',
        default=None,
        help='Global seed for RyoFaker fixtures'
    )
    group.addoption(
        '--ryofaker-locale',
        action='store',
        default='en_US',
        help='Default locale for RyoFaker fixtures'
    )


# Helper functions for tests
def assert_valid_email(email: str):
    """Assert email format is valid."""
    import re
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    assert re.match(pattern, email), f"Invalid email format: {email}"


def assert_valid_url(url: str):
    """Assert URL format is valid."""
    import re
    pattern = r'^https?://[\w\.-]+\.\w+'
    assert re.match(pattern, url), f"Invalid URL format: {url}"


def assert_valid_phone(phone: str):
    """Assert phone number format is valid."""
    import re
    # Simple check for digits and common separators
    pattern = r'^[\d\s\-\(\)\+]+$'
    assert re.match(pattern, phone), f"Invalid phone format: {phone}"
