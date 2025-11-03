"""
RyoFaker Quality Module
=======================

Data quality testing features for QA engineers.

This module provides:
- NULL value injection at configurable rates
- Duplicate row generation
- Constraint violation injection
- Edge case and boundary value generation

Example:
    >>> from ryofaker import RyoFaker
    >>> from ryofaker.quality import QualityInjector
    >>> 
    >>> rf = RyoFaker()
    >>> injector = QualityInjector(rf)
    >>> 
    >>> # Inject nulls
    >>> df_with_nulls = injector.inject_nulls(df, columns=['email'], rate=0.1)
    >>> 
    >>> # Inject duplicates
    >>> df_with_dupes = injector.inject_duplicates(df, rate=0.05)
"""

from ryofaker.quality.duplicates import DuplicateGenerator
from ryofaker.quality.edge_cases import EdgeCaseGenerator
from ryofaker.quality.nulls import NullInjector
from ryofaker.quality.violations import ViolationInjector

# Main injector class that orchestrates all quality features
from ryofaker.quality.injector import QualityInjector

__all__ = (
    "QualityInjector",
    "NullInjector",
    "DuplicateGenerator",
    "ViolationInjector",
    "EdgeCaseGenerator",
)
