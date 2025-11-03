"""
RyoFaker Pytest Plugin
======================

Pytest fixtures and helpers for test data generation.

Installation:
    Add to conftest.py:
    
    pytest_plugins = ['ryofaker.contrib.pytest.plugin']

Fixtures:
    - ryofaker: RyoFaker instance
    - ryofaker_seed: Seeded RyoFaker instance
    - ryofaker_locale: Locale-specific RyoFaker instance
"""

__all__ = ("plugin",)
