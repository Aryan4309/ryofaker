"""
Schema Compiler - Convert Schema to Execution Plan
===================================================

Compiles schema definitions into executable data generation plans
with resolved dependencies and optimized execution order.
"""

from typing import Any, Dict, List

import networkx as nx

from ryofaker.exceptions import CircularReferenceError, SchemaValidationError


class SchemaCompiler:
    """
    Compile schema into execution plan.
    
    Resolves:
    - Table dependency order (based on FKs)
    - Column generation order
    - Relationship constraints
    - Data distribution specifications
    
    Uses NetworkX to detect circular dependencies and compute
    topological sort for optimal execution order.
    
    Example:
        >>> compiler = SchemaCompiler()
        >>> plan = compiler.compile(schema)
        >>> print(plan['execution_order'])  # ['customers', 'orders']
    """
    
    def compile(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compile schema into execution plan.
        
        Args:
            schema: Validated schema dictionary
        
        Returns:
            dict: Execution plan with table order and generation specs
        
        Raises:
            CircularReferenceError: If circular FK dependencies detected
            SchemaValidationError: If schema cannot be compiled
        
        Example:
            >>> plan = compiler.compile(schema)
            >>> for table in plan['execution_order']:
            ...     print(f"Generate {table}")
        """
        tables = schema.get("tables", {})
        
        # Build dependency graph
        dep_graph = self._build_dependency_graph(tables)
        
        # Detect circular references
        if not nx.is_directed_acyclic_graph(dep_graph):
            cycles = list(nx.simple_cycles(dep_graph))
            raise CircularReferenceError(
                f"Circular foreign key dependencies detected: {cycles}",
                cycle=cycles[0] if cycles else [],
            )
        
        # Compute execution order (topological sort)
        execution_order = list(nx.topological_sort(dep_graph))
        
        # Build execution plan
        plan = {
            "execution_order": execution_order,
            "tables": {},
        }
        
        # Compile each table
        for table_name in execution_order:
            table_spec = tables[table_name]
            plan["tables"][table_name] = self._compile_table(table_name, table_spec, tables)
        
        # Add relationships
        plan["relationships"] = schema.get("relationships", [])
        
        # Add quality configuration
        plan["quality"] = schema.get("quality", {})
        
        return plan
    
    def _build_dependency_graph(self, tables: Dict[str, Dict[str, Any]]) -> nx.DiGraph:
        """
        Build directed graph of table dependencies based on foreign keys.
        
        Args:
            tables: Dictionary of table specifications
        
        Returns:
            networkx.DiGraph: Dependency graph (edge: child → parent)
        """
        graph = nx.DiGraph()
        
        # Add all tables as nodes
        for table_name in tables.keys():
            graph.add_node(table_name)
        
        # Add edges for foreign key dependencies
        for table_name, table_spec in tables.items():
            columns = table_spec.get("columns", {})
            
            for col_name, col_spec in columns.items():
                fk = col_spec.get("foreign_key")
                if fk:
                    # Parse foreign key: "parent_table.parent_column"
                    parent_table = fk.split(".")[0]
                    
                    # Add edge: child → parent (child depends on parent)
                    graph.add_edge(table_name, parent_table)
        
        return graph
    
    def _compile_table(
        self,
        table_name: str,
        table_spec: Dict[str, Any],
        all_tables: Dict[str, Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Compile individual table specification.
        
        Args:
            table_name: Name of the table
            table_spec: Table specification from schema
            all_tables: All table specifications (for FK resolution)
        
        Returns:
            dict: Compiled table specification
        """
        compiled = {
            "rows": table_spec.get("rows"),
            "columns": {},
            "primary_key": None,
            "foreign_keys": {},
        }
        
        columns = table_spec.get("columns", {})
        
        for col_name, col_spec in columns.items():
            # Compile column
            compiled_col = {
                "provider": col_spec.get("provider"),
                "args": col_spec.get("args", {}),
                "unique": col_spec.get("unique", False),
                "nullable": col_spec.get("nullable", True),
            }
            
            # Track primary key
            if col_spec.get("primary_key", False):
                compiled["primary_key"] = col_name
                compiled_col["unique"] = True  # PKs must be unique
                compiled_col["nullable"] = False  # PKs cannot be null
            
            # Track foreign keys
            if "foreign_key" in col_spec:
                fk = col_spec["foreign_key"]
                compiled["foreign_keys"][col_name] = fk
            
            compiled["columns"][col_name] = compiled_col
        
        return compiled
    
    def get_table_dependencies(self, schema: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Get dependency map for all tables.
        
        Args:
            schema: Schema dictionary
        
        Returns:
            dict: table_name → [list of tables it depends on]
        
        Example:
            >>> deps = compiler.get_table_dependencies(schema)
            >>> print(deps['orders'])  # ['customers']
        """
        tables = schema.get("tables", {})
        graph = self._build_dependency_graph(tables)
        
        dependencies = {}
        for table_name in tables.keys():
            # Get all ancestors (tables this table depends on)
            dependencies[table_name] = list(graph.successors(table_name))
        
        return dependencies
