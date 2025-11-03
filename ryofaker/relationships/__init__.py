"""
RyoFaker Relationships Module
==============================

Referential integrity management for multi-table data generation.

This module provides:
- Foreign key registry for parent-child relationships
- Dependency graph resolution using NetworkX
- Constraint validation (unique, not null, etc.)
- Automatic FK value selection from parent tables

Example:
    >>> from ryofaker import RyoFaker
    >>> from ryofaker.relationships import RelationshipManager
    >>> 
    >>> rf = RyoFaker()
    >>> manager = RelationshipManager(rf)
    >>> data = manager.generate_related({
    ...     'customers': {'rows': 100, 'schema': {...}},
    ...     'orders': {'rows': 500, 'schema': {...}, 'fk': {'customer_id': 'customers.id'}},
    ... })
"""

from ryofaker.relationships.constraints import ConstraintValidator
from ryofaker.relationships.registry import ForeignKeyRegistry
from ryofaker.relationships.resolver import DependencyResolver

# Main manager class that orchestrates all relationship features
from ryofaker.relationships.manager import RelationshipManager

__all__ = (
    "RelationshipManager",
    "ForeignKeyRegistry",
    "DependencyResolver",
    "ConstraintValidator",
)
