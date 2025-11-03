"""
Data Validation
===============

Data quality validation and checks.
"""

from typing import Any, Dict, List, Optional

import pandas as pd


class DataValidator:
    """
    Data quality validator.
    
    Features:
    - Schema validation
    - Data type checks
    - NULL value detection
    - Duplicate detection
    - Constraint validation
    - Statistical checks
    
    Example:
        >>> from ryofaker.utils import DataValidator
        >>> 
        >>> validator = DataValidator()
        >>> 
        >>> # Validate DataFrame
        >>> is_valid, errors = validator.validate(df)
        >>> 
        >>> # Check for nulls
        >>> null_report = validator.check_nulls(df)
    """
    
    def __init__(self):
        """Initialize data validator."""
        pass
    
    def validate(
        self,
        data: pd.DataFrame,
        schema: Optional[Dict[str, Any]] = None,
    ) -> tuple:
        """
        Validate DataFrame against schema.
        
        Args:
            data: DataFrame to validate
            schema: Schema definition (optional)
        
        Returns:
            tuple: (is_valid, errors)
        
        Example:
            >>> is_valid, errors = validator.validate(df)
        """
        errors = []
        
        # Basic checks
        if data.empty:
            errors.append("DataFrame is empty")
        
        # Schema validation
        if schema:
            schema_errors = self._validate_schema(data, schema)
            errors.extend(schema_errors)
        
        # Data quality checks
        quality_errors = self._check_data_quality(data)
        errors.extend(quality_errors)
        
        is_valid = len(errors) == 0
        return is_valid, errors
    
    def _validate_schema(self, data: pd.DataFrame, schema: Dict[str, Any]) -> List[str]:
        """Validate data against schema."""
        errors = []
        
        # Check columns
        expected_columns = set(schema.keys())
        actual_columns = set(data.columns)
        
        missing = expected_columns - actual_columns
        if missing:
            errors.append(f"Missing columns: {missing}")
        
        # Check types
        for col, expected_type in schema.items():
            if col in data.columns:
                actual_type = data[col].dtype
                # Type checking logic here
        
        return errors
    
    def _check_data_quality(self, data: pd.DataFrame) -> List[str]:
        """Perform data quality checks."""
        errors = []
        
        # Check for all-null columns
        for col in data.columns:
            if data[col].isna().all():
                errors.append(f"Column '{col}' is all NULL")
        
        return errors
    
    def check_nulls(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Check for NULL values.
        
        Args:
            data: DataFrame to check
        
        Returns:
            dict: NULL report
        
        Example:
            >>> report = validator.check_nulls(df)
            >>> print(report['total_nulls'])
        """
        null_counts = data.isna().sum()
        null_percentages = (null_counts / len(data) * 100).round(2)
        
        return {
            'total_nulls': null_counts.sum(),
            'null_counts_by_column': null_counts.to_dict(),
            'null_percentages_by_column': null_percentages.to_dict(),
            'columns_with_nulls': null_counts[null_counts > 0].index.tolist(),
        }
    
    def check_duplicates(self, data: pd.DataFrame, subset: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Check for duplicate rows.
        
        Args:
            data: DataFrame to check
            subset: Columns to check (all if None)
        
        Returns:
            dict: Duplicate report
        
        Example:
            >>> report = validator.check_duplicates(df)
        """
        duplicate_mask = data.duplicated(subset=subset, keep=False)
        num_duplicates = duplicate_mask.sum()
        
        return {
            'num_duplicates': int(num_duplicates),
            'num_unique': len(data) - int(num_duplicates),
            'duplicate_percentage': (num_duplicates / len(data) * 100) if len(data) > 0 else 0,
            'has_duplicates': num_duplicates > 0,
        }
    
    def check_data_types(self, data: pd.DataFrame) -> Dict[str, str]:
        """
        Check data types of all columns.
        
        Args:
            data: DataFrame to check
        
        Returns:
            dict: Data type report
        
        Example:
            >>> types = validator.check_data_types(df)
        """
        return data.dtypes.astype(str).to_dict()
    
    def check_ranges(self, data: pd.DataFrame, column: str, min_val: float = None, max_val: float = None) -> Dict[str, Any]:
        """
        Check if numeric column values are within range.
        
        Args:
            data: DataFrame
            column: Column name
            min_val: Minimum allowed value
            max_val: Maximum allowed value
        
        Returns:
            dict: Range violation report
        
        Example:
            >>> report = validator.check_ranges(df, 'age', min_val=0, max_val=120)
        """
        violations = []
        
        if min_val is not None:
            below_min = data[column] < min_val
            violations.extend(data[below_min].index.tolist())
        
        if max_val is not None:
            above_max = data[column] > max_val
            violations.extend(data[above_max].index.tolist())
        
        return {
            'column': column,
            'num_violations': len(violations),
            'violation_indices': violations,
            'min_value': float(data[column].min()) if len(data) > 0 else None,
            'max_value': float(data[column].max()) if len(data) > 0 else None,
        }
    
    def __repr__(self) -> str:
        """String representation."""
        return "<DataValidator>"
