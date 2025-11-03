"""
Dependency Resolver - Table Generation Order
=============================================

Resolves table dependencies using NetworkX to determine optimal
generation order that respects foreign key constraints.
"""

from typing import Dict, List, Set

import networkx as nx

from ryofaker.exceptions import CircularReferenceError


class DependencyResolver:
    """
    Resolve table dependencies for correct generation order.
    
    Uses NetworkX directed graph to:
    - Model FK dependencies between tables
    - Detect circular references
    - Compute topological sort for execution order
    - Identify independent tables that can be generated in parallel
    
    Example:
        >>> resolver = DependencyResolver()
        >>> 
        >>> # Define tables and their FKs
        >>> resolver.add_table('customers')
        >>> resolver.add_table('orders', dependencies=['customers'])
        >>> resolver.add_table('order_items', dependencies=['orders', 'products'])
        >>> resolver.add_table('products')
        >>> 
        >>> # Get generation order
        >>> order = resolver.get_execution_order()
        >>> print(order)  # ['customers', 'products', 'orders', 'order_items']
    """
    
    def __init__(self):
        """Initialize empty dependency graph."""
        self._graph = nx.DiGraph()
    
    def add_table(self, table_name: str, dependencies: List[str] = None) -> None:
        """
        Add a table to the dependency graph.
        
        Args:
            table_name: Name of the table
            dependencies: List of parent table names (FK references)
        
        Example:
            >>> resolver.add_table('orders', dependencies=['customers'])
        """
        # Add table as node
        self._graph.add_node(table_name)
        
        # Add edges for dependencies (child → parent)
        if dependencies:
            for parent_table in dependencies:
                # Ensure parent table exists in graph
                if parent_table not in self._graph:
                    self._graph.add_node(parent_table)
                
                # Add edge: child depends on parent
                self._graph.add_edge(table_name, parent_table)
    
    def add_relationship(self, child_table: str, parent_table: str) -> None:
        """
        Add a single FK relationship.
        
        Args:
            child_table: Table with FK
            parent_table: Table with PK
        
        Example:
            >>> resolver.add_relationship('orders', 'customers')
        """
        # Ensure both tables exist
        if child_table not in self._graph:
            self._graph.add_node(child_table)
        if parent_table not in self._graph:
            self._graph.add_node(parent_table)
        
        # Add dependency edge
        self._graph.add_edge(child_table, parent_table)
    
    def get_execution_order(self) -> List[str]:
        """
        Get optimal table generation order.
        
        Returns:
            list: Table names in topological order (parents before children)
        
        Raises:
            CircularReferenceError: If circular FK dependencies detected
        
        Example:
            >>> order = resolver.get_execution_order()
            >>> for table in order:
            ...     generate_table(table)
        """
        # Check for circular references
        if not nx.is_directed_acyclic_graph(self._graph):
            cycles = list(nx.simple_cycles(self._graph))
            raise CircularReferenceError(
                f"Circular foreign key dependencies detected: {cycles}",
                cycle=cycles[0] if cycles else [],
            )
        
        # Compute topological sort
        return list(nx.topological_sort(self._graph))
    
    def get_dependencies(self, table_name: str) -> List[str]:
        """
        Get all tables that a given table depends on.
        
        Args:
            table_name: Table to check
        
        Returns:
            list: Parent tables (direct dependencies)
        
        Example:
            >>> deps = resolver.get_dependencies('orders')
            >>> print(deps)  # ['customers', 'products']
        """
        if table_name not in self._graph:
            return []
        
        # Get all successors (nodes that this table points to)
        return list(self._graph.successors(table_name))
    
    def get_dependents(self, table_name: str) -> List[str]:
        """
        Get all tables that depend on a given table.
        
        Args:
            table_name: Table to check
        
        Returns:
            list: Child tables that reference this table
        
        Example:
            >>> children = resolver.get_dependents('customers')
            >>> print(children)  # ['orders', 'payments']
        """
        if table_name not in self._graph:
            return []
        
        # Get all predecessors (nodes that point to this table)
        return list(self._graph.predecessors(table_name))
    
    def get_independent_tables(self) -> Set[str]:
        """
        Get tables with no dependencies (can be generated first).
        
        Returns:
            set: Table names with no FK dependencies
        
        Example:
            >>> independent = resolver.get_independent_tables()
            >>> # Generate these tables first in any order
        """
        independent = set()
        
        for table in self._graph.nodes():
            # Table is independent if it has no outgoing edges
            if self._graph.out_degree(table) == 0:
                independent.add(table)
        
        return independent
    
    def get_leaf_tables(self) -> Set[str]:
        """
        Get tables with no dependents (no other tables reference them).
        
        Returns:
            set: Table names that are not referenced by any FK
        
        Example:
            >>> leaves = resolver.get_leaf_tables()
            >>> # These tables can be deleted without FK violations
        """
        leaves = set()
        
        for table in self._graph.nodes():
            # Table is a leaf if it has no incoming edges
            if self._graph.in_degree(table) == 0:
                leaves.add(table)
        
        return leaves
    
    def has_circular_references(self) -> bool:
        """
        Check if circular FK dependencies exist.
        
        Returns:
            bool: True if circular references detected
        
        Example:
            >>> if resolver.has_circular_references():
            ...     print("Cannot generate data - fix circular FKs")
        """
        return not nx.is_directed_acyclic_graph(self._graph)
    
    def get_circular_references(self) -> List[List[str]]:
        """
        Get all circular reference cycles.
        
        Returns:
            list: List of cycles (each cycle is a list of table names)
        
        Example:
            >>> cycles = resolver.get_circular_references()
            >>> for cycle in cycles:
            ...     print(f"Circular dependency: {' -> '.join(cycle)}")
        """
        if nx.is_directed_acyclic_graph(self._graph):
            return []
        
        return list(nx.simple_cycles(self._graph))
    
    def visualize(self) -> str:
        """
        Get text representation of dependency graph.
        
        Returns:
            str: Human-readable graph description
        
        Example:
            >>> print(resolver.visualize())
        """
        lines = ["Dependency Graph:"]
        lines.append(f"  Tables: {len(self._graph.nodes())}")
        lines.append(f"  Relationships: {len(self._graph.edges())}")
        lines.append("")
        
        for table in self._graph.nodes():
            deps = self.get_dependencies(table)
            if deps:
                lines.append(f"  {table} → {deps}")
            else:
                lines.append(f"  {table} (independent)")
        
        return "\n".join(lines)
    
    def clear(self) -> None:
        """
        Clear all tables and dependencies.
        
        Example:
            >>> resolver.clear()
        """
        self._graph.clear()
    
    def __repr__(self) -> str:
        """String representation of resolver."""
        num_tables = len(self._graph.nodes())
        num_relationships = len(self._graph.edges())
        return f"<DependencyResolver(tables={num_tables}, relationships={num_relationships})>"
