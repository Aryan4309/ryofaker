"""
Foreign Key Registry - PK/FK Value Storage
===========================================

Manages primary key values and foreign key lookups across tables.
"""

import random
from collections import defaultdict
from typing import Any, Dict, List, Optional

from ryofaker.config import MAX_FK_RETRIES
from ryofaker.exceptions import ForeignKeyNotFoundError


class ForeignKeyRegistry:
    """
    Registry for managing primary and foreign key relationships.
    
    Stores primary key values from parent tables and provides methods
    to retrieve valid FK values when generating child records.
    
    Features:
    - Primary key storage per table
    - Random FK selection from parent PKs
    - Weighted FK selection for skewed distributions
    - FK availability checking
    - Statistics tracking
    
    Example:
        >>> registry = ForeignKeyRegistry()
        >>> 
        >>> # Store parent PKs
        >>> registry.register_primary_keys('customers', [1, 2, 3, 4, 5])
        >>> 
        >>> # Get FK value for child table
        >>> customer_id = registry.get_foreign_key('customers')
        >>> print(customer_id)  # Random value from [1, 2, 3, 4, 5]
    """
    
    def __init__(self):
        """Initialize empty FK registry."""
        # Storage: table_name → list of PK values
        self._pk_registry: Dict[str, List[Any]] = {}
        
        # FK usage statistics: (parent_table, child_table) → count
        self._fk_usage: Dict[tuple, int] = defaultdict(int)
        
        # FK distribution tracking: table_name → {pk_value: usage_count}
        self._pk_distribution: Dict[str, Dict[Any, int]] = defaultdict(lambda: defaultdict(int))
    
    def register_primary_keys(self, table_name: str, pk_values: List[Any]) -> None:
        """
        Register primary key values for a table.
        
        Args:
            table_name: Name of the parent table
            pk_values: List of primary key values
        
        Example:
            >>> registry.register_primary_keys('users', [1, 2, 3])
        """
        if table_name not in self._pk_registry:
            self._pk_registry[table_name] = []
        
        self._pk_registry[table_name].extend(pk_values)
    
    def register_primary_key(self, table_name: str, pk_value: Any) -> None:
        """
        Register a single primary key value.
        
        Args:
            table_name: Name of the parent table
            pk_value: Primary key value to register
        
        Example:
            >>> registry.register_primary_key('users', 123)
        """
        if table_name not in self._pk_registry:
            self._pk_registry[table_name] = []
        
        self._pk_registry[table_name].append(pk_value)
    
    def get_foreign_key(
        self,
        parent_table: str,
        child_table: Optional[str] = None,
        weighted: bool = False,
    ) -> Any:
        """
        Get a valid foreign key value from parent table's PKs.
        
        Args:
            parent_table: Name of the parent table
            child_table: Name of the child table (for statistics)
            weighted: If True, use weighted selection based on existing distribution
        
        Returns:
            Any: A primary key value from the parent table
        
        Raises:
            ForeignKeyNotFoundError: If parent table has no registered PKs
        
        Example:
            >>> fk_value = registry.get_foreign_key('customers', 'orders')
        """
        if parent_table not in self._pk_registry or not self._pk_registry[parent_table]:
            raise ForeignKeyNotFoundError(
                f"No primary keys available for table '{parent_table}'. "
                f"Ensure parent table is generated before child table.",
                table=child_table,
                reference=parent_table,
            )
        
        pk_values = self._pk_registry[parent_table]
        
        # Select FK value
        if weighted and parent_table in self._pk_distribution:
            # Weighted selection based on current distribution
            selected_fk = self._weighted_selection(parent_table)
        else:
            # Random uniform selection
            selected_fk = random.choice(pk_values)
        
        # Track usage
        if child_table:
            self._fk_usage[(parent_table, child_table)] += 1
        
        # Track distribution
        self._pk_distribution[parent_table][selected_fk] += 1
        
        return selected_fk
    
    def get_foreign_keys(
        self,
        parent_table: str,
        count: int,
        child_table: Optional[str] = None,
        weighted: bool = False,
    ) -> List[Any]:
        """
        Get multiple foreign key values.
        
        Args:
            parent_table: Name of the parent table
            count: Number of FK values to retrieve
            child_table: Name of the child table
            weighted: Use weighted selection
        
        Returns:
            list: List of FK values
        
        Example:
            >>> fk_values = registry.get_foreign_keys('customers', count=10)
        """
        return [
            self.get_foreign_key(parent_table, child_table, weighted)
            for _ in range(count)
        ]
    
    def _weighted_selection(self, parent_table: str) -> Any:
        """Select FK using weighted distribution (favor less-used PKs)."""
        pk_values = self._pk_registry[parent_table]
        distribution = self._pk_distribution[parent_table]
        
        # Calculate weights (inverse of usage count)
        weights = []
        for pk in pk_values:
            usage_count = distribution.get(pk, 0)
            # Weight = 1 / (usage_count + 1) to favor less-used PKs
            weight = 1.0 / (usage_count + 1)
            weights.append(weight)
        
        # Weighted random selection
        return random.choices(pk_values, weights=weights, k=1)[0]
    
    def has_primary_keys(self, table_name: str) -> bool:
        """
        Check if table has registered primary keys.
        
        Args:
            table_name: Table name to check
        
        Returns:
            bool: True if table has PKs registered
        
        Example:
            >>> if registry.has_primary_keys('customers'):
            ...     print("Ready to generate orders")
        """
        return table_name in self._pk_registry and len(self._pk_registry[table_name]) > 0
    
    def get_primary_key_count(self, table_name: str) -> int:
        """
        Get count of registered PKs for a table.
        
        Args:
            table_name: Table name
        
        Returns:
            int: Number of registered PKs
        
        Example:
            >>> count = registry.get_primary_key_count('customers')
            >>> print(f"Can generate up to {count * 5} related orders")
        """
        if table_name not in self._pk_registry:
            return 0
        return len(self._pk_registry[table_name])
    
    def get_fk_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about FK usage.
        
        Returns:
            dict: Statistics including usage counts and distribution
        
        Example:
            >>> stats = registry.get_fk_statistics()
            >>> print(stats['total_fk_relationships'])
        """
        stats = {
            "tables_with_pks": list(self._pk_registry.keys()),
            "total_pk_count": sum(len(pks) for pks in self._pk_registry.values()),
            "fk_usage": dict(self._fk_usage),
            "total_fk_relationships": len(self._fk_usage),
            "pk_distribution": {
                table: dict(dist) for table, dist in self._pk_distribution.items()
            },
        }
        return stats
    
    def clear(self) -> None:
        """
        Clear all registered PKs and statistics.
        
        Example:
            >>> registry.clear()
        """
        self._pk_registry.clear()
        self._fk_usage.clear()
        self._pk_distribution.clear()
    
    def clear_table(self, table_name: str) -> None:
        """
        Clear PKs for a specific table.
        
        Args:
            table_name: Table to clear
        
        Example:
            >>> registry.clear_table('customers')
        """
        if table_name in self._pk_registry:
            del self._pk_registry[table_name]
        
        if table_name in self._pk_distribution:
            del self._pk_distribution[table_name]
        
        # Remove FK usage entries involving this table
        keys_to_remove = [
            key for key in self._fk_usage.keys() if table_name in key
        ]
        for key in keys_to_remove:
            del self._fk_usage[key]
    
    def __repr__(self) -> str:
        """String representation of registry."""
        num_tables = len(self._pk_registry)
        total_pks = sum(len(pks) for pks in self._pk_registry.values())
        return f"<ForeignKeyRegistry(tables={num_tables}, total_pks={total_pks})>"

