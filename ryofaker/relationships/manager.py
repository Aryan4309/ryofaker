"""
Relationship Manager - Main Orchestration
==========================================

Orchestrates FK registry, dependency resolution, and constraint validation
for multi-table data generation with referential integrity.
"""

from typing import Any, Dict, List, Optional

from ryofaker.relationships.constraints import ConstraintValidator
from ryofaker.relationships.registry import ForeignKeyRegistry
from ryofaker.relationships.resolver import DependencyResolver


class RelationshipManager:
    """
    Main relationship management coordinator.
    
    Combines:
    - FK registry for PK/FK tracking
    - Dependency resolver for generation order
    - Constraint validator for data integrity
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> from ryofaker.relationships import RelationshipManager
        >>> 
        >>> rf = RyoFaker()
        >>> manager = RelationshipManager(rf)
        >>> 
        >>> data = manager.generate_related({
        ...     'customers': {
        ...         'rows': 100,
        ...         'schema': {'id': 'uuid4', 'name': 'name'}
        ...     },
        ...     'orders': {
        ...         'rows': 500,
        ...         'schema': {'id': 'uuid4', 'customer_id': 'fk:customers.id', 'total': 'pydecimal'}
        ...     }
        ... })
    """
    
    def __init__(self, faker_instance):
        """
        Initialize RelationshipManager.
        
        Args:
            faker_instance: RyoFaker instance for data generation
        """
        self.faker = faker_instance
        self.registry = ForeignKeyRegistry()
        self.resolver = DependencyResolver()
        self.validator = ConstraintValidator()
    
    def generate_related(
        self,
        tables: Dict[str, Dict[str, Any]],
        format: str = "pandas",
        validate: bool = True,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """
        Generate related tables with guaranteed FK integrity.
        
        Args:
            tables: Table definitions with schemas and relationships
            format: Output format ('pandas', 'dict', etc.)
            validate: Whether to validate constraints
            **kwargs: Additional parameters
        
        Returns:
            dict: Generated data for all tables
        
        Example:
            >>> data = manager.generate_related({...})
        """
        # Build dependency graph
        self._build_dependency_graph(tables)
        
        # Get execution order
        execution_order = self.resolver.get_execution_order()
        
        # Generate tables in order
        generated_data = {}
        
        for table_name in execution_order:
            table_spec = tables[table_name]
            
            # Generate table data
            table_data = self._generate_table_with_fks(
                table_name=table_name,
                table_spec=table_spec,
                validate=validate,
            )
            
            generated_data[table_name] = table_data
        
        # Format output
        from ryofaker.emitters import get_emitter
        emitter = get_emitter(format)
        return emitter.emit(generated_data, **kwargs)
    
    def _build_dependency_graph(self, tables: Dict[str, Dict[str, Any]]) -> None:
        """Build dependency graph from table definitions."""
        self.resolver.clear()
        
        for table_name, table_spec in tables.items():
            # Find FK dependencies
            dependencies = []
            schema = table_spec.get('schema', {})
            
            for col_name, col_spec in schema.items():
                # Check for FK specification (format: "fk:parent_table.parent_column")
                if isinstance(col_spec, str) and col_spec.startswith('fk:'):
                    fk_ref = col_spec.split(':', 1)[1]
                    parent_table = fk_ref.split('.')[0]
                    dependencies.append(parent_table)
            
            # Add table to resolver
            self.resolver.add_table(table_name, dependencies=dependencies)
    
    def _generate_table_with_fks(
        self,
        table_name: str,
        table_spec: Dict[str, Any],
        validate: bool,
    ) -> list:
        """Generate table data with FK resolution."""
        rows = []
        num_rows = table_spec.get('rows', 100)
        schema = table_spec.get('schema', {})
        
        for _ in range(num_rows):
            row = {}
            
            for col_name, col_spec in schema.items():
                # Handle FK
                if isinstance(col_spec, str) and col_spec.startswith('fk:'):
                    fk_ref = col_spec.split(':', 1)[1]
                    parent_table, parent_column = fk_ref.split('.')
                    
                    # Get FK value from registry
                    row[col_name] = self.registry.get_foreign_key(
                        parent_table=parent_table,
                        child_table=table_name,
                    )
                
                # Handle regular provider
                else:
                    provider_name = col_spec if isinstance(col_spec, str) else col_spec.get('provider')
                    provider_method = getattr(self.faker, provider_name, None)
                    
                    if provider_method:
                        args = col_spec.get('args', {}) if isinstance(col_spec, dict) else {}
                        row[col_name] = provider_method(**args)
                    else:
                        row[col_name] = None
            
            rows.append(row)
        
        # Register PKs if table has primary key
        pk_column = self._find_primary_key(schema)
        if pk_column:
            pk_values = [row[pk_column] for row in rows]
            self.registry.register_primary_keys(table_name, pk_values)
            
            # Validate uniqueness if requested
            if validate:
                self.validator.validate_unique(pk_values, table_name, pk_column)
        
        return rows
    
    def _find_primary_key(self, schema: Dict[str, Any]) -> Optional[str]:
        """Find primary key column in schema."""
        for col_name, col_spec in schema.items():
            if isinstance(col_spec, dict) and col_spec.get('primary_key'):
                return col_name
        return None
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get relationship statistics.
        
        Returns:
            dict: Combined statistics from registry, resolver, and validator
        """
        return {
            "fk_registry": self.registry.get_fk_statistics(),
            "dependency_graph": {
                "execution_order": self.resolver.get_execution_order(),
                "independent_tables": list(self.resolver.get_independent_tables()),
                "leaf_tables": list(self.resolver.get_leaf_tables()),
            },
            "validation": self.validator.get_statistics(),
        }
    
    def clear(self) -> None:
        """Clear all relationship data."""
        self.registry.clear()
        self.resolver.clear()
        self.validator.clear()
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<RelationshipManager(faker={self.faker})>"
