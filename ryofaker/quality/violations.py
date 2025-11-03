"""
Constraint Violation Injector
==============================

Inject constraint violations for testing data validation logic.
"""

import random
from typing import Any, Dict, List, Optional

import pandas as pd

from ryofaker.exceptions import DataQualityError


class ViolationInjector:
    """
    Inject constraint violations for testing.
    
    Violations:
    - Unique constraint violations (duplicate PKs)
    - Foreign key violations (invalid FK references)
    - Check constraint violations (invalid ranges, formats)
    - NOT NULL violations (already covered by NullInjector)
    - Data type violations (wrong type)
    
    Example:
        >>> injector = ViolationInjector()
        >>> 
        >>> # Inject duplicate primary keys
        >>> df_violation = injector.inject_unique_violation(df, column='user_id', count=5)
        >>> 
        >>> # Inject invalid foreign keys
        >>> df_violation = injector.inject_fk_violation(df, column='customer_id', count=10)
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize violation injector.
        
        Args:
            seed: Random seed
        """
        self.seed = seed
        if seed is not None:
            random.seed(seed)
        
        self._stats = {
            "unique_violations": 0,
            "fk_violations": 0,
            "check_violations": 0,
            "type_violations": 0,
        }
    
    def inject_unique_violation(
        self,
        df: pd.DataFrame,
        column: str,
        count: int = 1,
    ) -> pd.DataFrame:
        """
        Inject duplicate values in a unique column.
        
        Args:
            df: DataFrame to modify
            column: Column with unique constraint
            count: Number of violations to inject
        
        Returns:
            DataFrame with duplicate values
        
        Example:
            >>> # Force 5 rows to have duplicate PKs
            >>> df_violation = injector.inject_unique_violation(df, 'id', count=5)
        """
        df_copy = df.copy()
        
        if column not in df_copy.columns:
            raise DataQualityError(f"Column '{column}' not found", parameter="column", value=column)
        
        num_rows = len(df_copy)
        if count >= num_rows:
            count = num_rows - 1
        
        # Select random rows to make duplicates
        violation_indices = random.sample(range(num_rows), count)
        
        # Pick a value to duplicate
        duplicate_value = df_copy[column].iloc[0]
        
        # Set violations
        for idx in violation_indices:
            df_copy.loc[idx, column] = duplicate_value
            self._stats["unique_violations"] += 1
        
        return df_copy
    
    def inject_fk_violation(
        self,
        df: pd.DataFrame,
        column: str,
        invalid_value: Any = -9999,
        count: int = 1,
    ) -> pd.DataFrame:
        """
        Inject invalid foreign key references.
        
        Args:
            df: DataFrame to modify
            column: FK column
            invalid_value: Value that doesn't exist in parent table
            count: Number of violations
        
        Returns:
            DataFrame with FK violations
        
        Example:
            >>> df_violation = injector.inject_fk_violation(df, 'customer_id', invalid_value=99999)
        """
        df_copy = df.copy()
        
        if column not in df_copy.columns:
            raise DataQualityError(f"Column '{column}' not found", parameter="column", value=column)
        
        num_rows = len(df_copy)
        count = min(count, num_rows)
        
        # Select random rows
        violation_indices = random.sample(range(num_rows), count)
        
        # Set invalid FK value
        for idx in violation_indices:
            df_copy.loc[idx, column] = invalid_value
            self._stats["fk_violations"] += 1
        
        return df_copy
    
    def inject_check_violation(
        self,
        df: pd.DataFrame,
        column: str,
        invalid_value: Any,
        count: int = 1,
    ) -> pd.DataFrame:
        """
        Inject CHECK constraint violations.
        
        Args:
            df: DataFrame to modify
            column: Column with CHECK constraint
            invalid_value: Value that violates constraint
            count: Number of violations
        
        Returns:
            DataFrame with CHECK violations
        
        Example:
            >>> # Age must be > 0, inject negative ages
            >>> df_violation = injector.inject_check_violation(df, 'age', invalid_value=-5)
        """
        df_copy = df.copy()
        
        if column not in df_copy.columns:
            raise DataQualityError(f"Column '{column}' not found", parameter="column", value=column)
        
        num_rows = len(df_copy)
        count = min(count, num_rows)
        
        violation_indices = random.sample(range(num_rows), count)
        
        for idx in violation_indices:
            df_copy.loc[idx, column] = invalid_value
            self._stats["check_violations"] += 1
        
        return df_copy
    
    def inject_type_violation(
        self,
        df: pd.DataFrame,
        column: str,
        invalid_value: Any = "INVALID",
        count: int = 1,
    ) -> pd.DataFrame:
        """
        Inject data type violations.
        
        Args:
            df: DataFrame to modify
            column: Column to violate
            invalid_value: Value of wrong type
            count: Number of violations
        
        Returns:
            DataFrame with type violations
        
        Example:
            >>> # Age should be int, inject string
            >>> df_violation = injector.inject_type_violation(df, 'age', invalid_value='twenty')
        """
        df_copy = df.copy()
        
        if column not in df_copy.columns:
            raise DataQualityError(f"Column '{column}' not found", parameter="column", value=column)
        
        num_rows = len(df_copy)
        count = min(count, num_rows)
        
        violation_indices = random.sample(range(num_rows), count)
        
        for idx in violation_indices:
            df_copy.loc[idx, column] = invalid_value
            self._stats["type_violations"] += 1
        
        return df_copy
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get violation statistics."""
        return self._stats.copy()
    
    def reset_statistics(self) -> None:
        """Reset counters."""
        self._stats = {
            "unique_violations": 0,
            "fk_violations": 0,
            "check_violations": 0,
            "type_violations": 0,
        }
    
    def __repr__(self) -> str:
        """String representation."""
        total = sum(self._stats.values())
        return f"<ViolationInjector(violations={total})>"
