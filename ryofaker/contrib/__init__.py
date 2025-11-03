"""
RyoFaker Contrib Module
=======================

Third-party integrations and plugins:
- pytest: Test fixtures and helpers
- jupyter: IPython/Jupyter magic commands

Example:
    # Pytest integration
    >>> # Install plugin in conftest.py
    >>> pytest_plugins = ['ryofaker.contrib.pytest.plugin']
    >>> 
    >>> # Use in tests
    >>> def test_user(ryofaker):
    ...     user = ryofaker.name()
    ...     assert user
    
    # Jupyter integration
    >>> # Load magic
    >>> %load_ext ryofaker.contrib.jupyter.magic
    >>> 
    >>> # Use magic commands
    >>> %%ryofaker users 100
    >>> name: name
    >>> email: email
"""

__all__ = (
    "pytest",
    "jupyter",
)
