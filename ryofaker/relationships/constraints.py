"""
Constraint Validator - Data Integrity Validation
=================================================

Validates data integrity constraints (unique, not null, check, etc.)
"""

from typing import Any, Dict, List, Set

from ryofaker.exceptions import DataQualityError


class ConstraintValidator:
    """
    Validate data integrity constraints.
    
    Supports:
    - Primary key uniqueness
    - Foreign key referential integrity
    - NOT NULL constraints
    - UNIQUE constraints
    - CHECK constraints (basic)
    - Data type validation
    
    Example:
        >>> validator = ConstraintValidator()
        >>> 
        >>> # Validate primary key uniqueness
        >>> pk_values = [1, 2, 3, 4, 5]
        >>> validator.validate_unique(pk_values, 'customers', 'customer_id')
        >>> 
        >>> # Validate NOT NULL
        >>> validator.validate_not_null(customer_id, 'customers', 'customer_id')
    """
    
    def __init__(self):
        """Initialize validator with constraint tracking."""
        # Track unique values: (table, column) → set of values
        self._unique_values: Dict[tuple, Set[Any]] = {}
        
        # Track null violations: (table, column) → count
        self._null_violations: Dict[tuple, int] = {}
    
    def validate_unique(
        self,
        values: List[Any],
        table_name: str,
        column_name: str,
        allow_null: bool = False,
    ) -> bool:
        """
        Validate uniqueness constraint.
        
        Args:
            values: List of values to check
            table_name: Table name
            column_name: Column name
            allow_null: Whether NULL values are allowed
        
        Returns:
            bool: True if all values are unique
        
        Raises:
            DataQualityError: If duplicate values found
        
        Example:
            >>> validator.validate_unique([1, 2, 3, 2], 'users', 'user_id')
            # Raises DataQualityError: Duplicate value 2
        """
        key = (table_name, column_name)
        
        # Initialize tracking
        if key not in self._unique_values:
            self._unique_values[key] = set()
        
        # Check for duplicates
        duplicates = []
        for value in values:
            # Skip NULL if allowed
            if allow_null and value is None:
                continue
            
            # Check if value already exists
            if value in self._unique_values[key]:
                duplicates.append(value)
            else:
                self._unique_values[key].add(value)
        
        # Report duplicates
        if duplicates:
            raise DataQualityError(
                f"Duplicate values in {table_name}.{column_name}: {duplicates[:10]}",
                parameter="unique",
                value=duplicates,
            )
        
        return True
    
    def validate_not_null(
        self,
        value: Any,
        table_name: str,
        column_name: str,
    ) -> bool:
        """
        Validate NOT NULL constraint.
        
        Args:
            value: Value to check
            table_name: Table name
            column_name: Column name
        
        Returns:
            bool: True if value is not NULL
        
        Raises:
            DataQualityError: If value is NULL
        
        Example:
            >>> validator.validate_not_null(None, 'users', 'user_id')
            # Raises DataQualityError
        """
        if value is None:
            key = (table_name, column_name)
            self._null_violations[key] = self._null_violations.get(key, 0) + 1
            
            raise DataQualityError(
                f"NULL value in NOT NULL column {table_name}.{column_name}",
                parameter="not_null",
                value=None,
            )
        
        return True
    
    def validate_foreign_key(
        self,
        fk_value: Any,
        parent_pk_values: Set[Any],
        child_table: str,
        parent_table: str,
        column_name: str,
    ) -> bool:
        """
        Validate foreign key referential integrity.
        
        Args:
            fk_value: FK value to validate
            parent_pk_values: Set of valid PK values from parent table
            child_table: Child table name
            parent_table: Parent table name
            column_name: FK column name
        
        Returns:
            bool: True if FK value exists in parent PKs
        
        Raises:
            DataQualityError: If FK value not found in parent PKs
        
        Example:
            >>> validator.validate_foreign_key(
            ...     fk_value=10,
            ...     parent_pk_values={1, 2, 3, 4, 5},
            ...     child_table='orders',
            ...     parent_table='customers',
            ...     column_name='customer_id',
            ... )
            # Raises DataQualityError: FK 10 not in parent PKs
        """
        if fk_value is not None and fk_value not in parent_pk_values:
            raise DataQualityError(
                f"Foreign key violation in {child_table}.{column_name}: "
                f"value {fk_value} does not exist in {parent_table}",
                parameter="foreign_key",
                value=fk_value,
            )
        
        return True
    
    def validate_data_type(
        self,
        value: Any,
        expected_type: type,
        table_name: str,
        column_name: str,
    ) -> bool:
        """
        Validate data type.
        
        Args:
            value: Value to validate
            expected_type: Expected Python type
            table_name: Table name
            column_name: Column name
        
        Returns:
            bool: True if value matches expected type
        
        Raises:
            DataQualityError: If type mismatch
        
        Example:
            >>> validator.validate_data_type('text', int, 'users', 'user_id')
            # Raises DataQualityError
        """
        if value is not None and not isinstance(value, expected_type):
            raise DataQualityError(
                f"Type mismatch in {table_name}.{column_name}: "
                f"expected {expected_type.__name__}, got {type(value).__name__}",
                parameter="data_type",
                value=value,
            )
        
        return True
    
    def validate_check_constraint(
        self,
        value: Any,
        constraint_func: callable,
        table_name: str,
        column_name: str,
        constraint_name: str = "check",
    ) -> bool:
        """
        Validate CHECK constraint using custom function.
        
        Args:
            value: Value to validate
            constraint_func: Function that returns True if valid
            table_name: Table name
            column_name: Column name
            constraint_name: Name of the constraint
        
        Returns:
            bool: True if constraint satisfied
        
        Raises:
            DataQualityError: If constraint violated
        
        Example:
            >>> validator.validate_check_constraint(
            ...     value=-5,
            ...     constraint_func=lambda x: x > 0,
            ...     table_name='products',
            ...     column_name='price',
            ...     constraint_name='price_positive',
            ... )
            # Raises DataQualityError
        """
        if not constraint_func(value):
            raise DataQualityError(
                f"CHECK constraint '{constraint_name}' violated in "
                f"{table_name}.{column_name}: value {value}",
                parameter="check_constraint",
                value=value,
            )
        
        return True
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get validation statistics.
        
        Returns:
            dict: Statistics about validated constraints
        
        Example:
            >>> stats = validator.get_statistics()
            >>> print(stats['unique_columns_validated'])
        """
        return {
            "unique_columns_validated": len(self._unique_values),
            "unique_values_tracked": sum(len(vals) for vals in self._unique_values.values()),
            "null_violations": dict(self._null_violations),
            "total_null_violations": sum(self._null_violations.values()),
        }
    
    def clear(self) -> None:
        """Clear all tracked constraints and violations."""
        self._unique_values.clear()
        self._null_violations.clear()
    
    def __repr__(self) -> str:
        """String representation of validator."""
        num_unique = len(self._unique_values)
        num_violations = sum(self._null_violations.values())
        return f"<ConstraintValidator(unique_cols={num_unique}, violations={num_violations})>"
