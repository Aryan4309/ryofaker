"""
Quality Injector - Main Orchestration
======================================

Main coordinator for all data quality testing features.
"""

from typing import Any, Dict, List, Optional, Union

import pandas as pd

from ryofaker.quality.duplicates import DuplicateGenerator
from ryofaker.quality.edge_cases import EdgeCaseGenerator
from ryofaker.quality.nulls import NullInjector
from ryofaker.quality.violations import ViolationInjector


class QualityInjector:
    """
    Main quality injector coordinator.
    
    Combines all quality testing features:
    - NULL injection
    - Duplicate generation
    - Constraint violations
    - Edge cases
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker()
        >>> injector = rf.quality
        >>> 
        >>> # Inject nulls
        >>> df_nulls = injector.inject_nulls(df, columns=['email'], rate=0.1)
        >>> 
        >>> # Inject duplicates
        >>> df_dupes = injector.inject_duplicates(df, rate=0.05)
    """
    
    def __init__(self, faker_instance):
        """
        Initialize QualityInjector.
        
        Args:
            faker_instance: RyoFaker instance
        """
        self.faker = faker_instance
        self.null_injector = NullInjector()
        self.duplicate_generator = DuplicateGenerator()
        self.violation_injector = ViolationInjector()
        self.edge_case_generator = EdgeCaseGenerator()
    
    # Delegate to sub-injectors
    def inject_nulls(self, data, columns: List[str], rate: float = 0.1, **kwargs):
        """Inject NULL values."""
        return self.null_injector.inject(data, columns, rate, **kwargs)
    
    def inject_duplicates(self, data, rate: float = 0.05, **kwargs):
        """Inject duplicate rows."""
        return self.duplicate_generator.inject_exact(data, rate, **kwargs)
    
    def inject_unique_violation(self, df, column: str, count: int = 1):
        """Inject unique constraint violations."""
        return self.violation_injector.inject_unique_violation(df, column, count)
    
    def inject_fk_violation(self, df, column: str, invalid_value=-9999, count: int = 1):
        """Inject foreign key violations."""
        return self.violation_injector.inject_fk_violation(df, column, invalid_value, count)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get combined statistics from all injectors."""
        return {
            "nulls": self.null_injector.get_statistics(),
            "duplicates": self.duplicate_generator.get_statistics(),
            "violations": self.violation_injector.get_statistics(),
        }
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<QualityInjector(faker={self.faker})>"
