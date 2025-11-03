"""
RyoFaker Testing Providers
===========================

Custom providers for testing scenarios:
- edge_cases: Boundary values, special characters, unicode edge cases
- stress: Load testing data (large blobs, deep JSON structures)
- regression: Fixed seeded datasets for regression testing

Example:
    >>> from ryofaker import RyoFaker
    >>> rf = RyoFaker()
    >>> 
    >>> # Edge cases
    >>> print(rf.max_varchar(255))
    >>> print(rf.sql_injection())
    >>> 
    >>> # Stress testing
    >>> print(rf.large_text(size_mb=10))
    >>> print(rf.deep_json(depth=100))
    >>> 
    >>> # Regression datasets
    >>> dataset = rf.regression_dataset('user_profile', seed=12345)
"""

__all__ = (
    "edge_cases",
    "stress",
    "regression",
)
