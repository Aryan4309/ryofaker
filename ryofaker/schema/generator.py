"""
Schema Generator - Main Schema-Driven Generation
=================================================

Orchestrates schema parsing, validation, compilation, and data generation.
"""

from typing import Any, Dict, Optional, Union

from ryofaker.schema.compiler import SchemaCompiler
from ryofaker.schema.parser import SchemaParser
from ryofaker.schema.validator import SchemaValidator


class SchemaGenerator:
    """
    Main schema-driven data generator.
    
    Coordinates:
    - Schema parsing (JSON/YAML)
    - Schema validation
    - Schema compilation
    - Data generation execution
    - Output formatting
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> from ryofaker.schema import SchemaGenerator
        >>> 
        >>> rf = RyoFaker()
        >>> generator = SchemaGenerator(rf)
        >>> data = generator.generate_from_file('schema.json', rows=1000)
    """
    
    def __init__(self, faker_instance):
        """
        Initialize SchemaGenerator.
        
        Args:
            faker_instance: RyoFaker instance to use for generation
        """
        self.faker = faker_instance
        self.parser = SchemaParser()
        self.validator = SchemaValidator()
        self.compiler = SchemaCompiler()
    
    def generate_from_file(
        self,
        schema_path: str,
        rows: Optional[int] = None,
        format: str = "pandas",
        output: Optional[str] = None,
        **kwargs: Any,
    ) -> Union[Dict, Any]:
        """
        Generate data from schema file.
        
        Args:
            schema_path: Path to schema file
            rows: Number of rows to generate (overrides schema)
            format: Output format ('pandas', 'dict', 'csv', etc.)
            output: Output file path (for file formats)
            **kwargs: Additional generation parameters
        
        Returns:
            dict or DataFrame: Generated data
        
        Example:
            >>> data = generator.generate_from_file('customer.json', rows=100)
        """
        # Parse schema
        schema = self.parser.load(schema_path)
        
        # Validate schema
        self.validator.validate(schema)
        
        # Compile to execution plan
        plan = self.compiler.compile(schema)
        
        # Generate data
        return self.generate_from_plan(plan, rows=rows, format=format, output=output, **kwargs)
    
    def generate_from_dict(
        self,
        schema: Dict[str, Any],
        rows: Optional[int] = None,
        format: str = "pandas",
        **kwargs: Any,
    ) -> Union[Dict, Any]:
        """
        Generate data from schema dictionary.
        
        Args:
            schema: Schema dictionary
            rows: Number of rows to generate
            format: Output format
            **kwargs: Additional parameters
        
        Returns:
            Generated data
        """
        # Validate
        self.validator.validate(schema)
        
        # Compile
        plan = self.compiler.compile(schema)
        
        # Generate
        return self.generate_from_plan(plan, rows=rows, format=format, **kwargs)
    
    def generate_from_plan(
        self,
        plan: Dict[str, Any],
        rows: Optional[int] = None,
        format: str = "pandas",
        output: Optional[str] = None,
        **kwargs: Any,
    ) -> Union[Dict, Any]:
        """
        Generate data from compiled execution plan.
        
        Args:
            plan: Compiled execution plan
            rows: Row count override
            format: Output format
            output: Output file path
            **kwargs: Additional parameters
        
        Returns:
            Generated data in requested format
        """
        # Import emitters here to avoid circular imports
        from ryofaker.emitters import get_emitter
        
        generated_data = {}
        pk_registries = {}  # Store PKs for FK resolution
        
        # Generate tables in dependency order
        for table_name in plan["execution_order"]:
            table_plan = plan["tables"][table_name]
            
            # Override row count if specified
            num_rows = rows or table_plan["rows"]
            
            # Generate table data
            table_data = self._generate_table(
                table_name=table_name,
                table_plan=table_plan,
                num_rows=num_rows,
                pk_registries=pk_registries,
            )
            
            generated_data[table_name] = table_data
        
        # Apply quality injections if specified
        quality_config = plan.get("quality", {})
        if quality_config:
            generated_data = self._apply_quality_injections(generated_data, quality_config)
        
        # Format output
        emitter = get_emitter(format)
        return emitter.emit(generated_data, output=output, **kwargs)
    
    def _generate_table(
        self,
        table_name: str,
        table_plan: Dict[str, Any],
        num_rows: int,
        pk_registries: Dict[str, list],
    ) -> list:
        """Generate data for a single table."""
        rows = []
        
        for _ in range(num_rows):
            row = {}
            
            for col_name, col_spec in table_plan["columns"].items():
                # Check if foreign key
                if col_name in table_plan["foreign_keys"]:
                    fk_ref = table_plan["foreign_keys"][col_name]
                    ref_table, ref_column = fk_ref.split(".")
                    
                    # Select random PK from parent table
                    if ref_table in pk_registries and pk_registries[ref_table]:
                        row[col_name] = self.faker.random.choice(pk_registries[ref_table])
                    else:
                        row[col_name] = None  # Parent has no records yet
                
                else:
                    # Generate value using provider
                    provider_method = getattr(self.faker, col_spec["provider"], None)
                    if provider_method:
                        args = col_spec.get("args", {})
                        row[col_name] = provider_method(**args)
                    else:
                        row[col_name] = None
            
            rows.append(row)
        
        # Store PKs for FK resolution
        if table_plan["primary_key"]:
            pk_col = table_plan["primary_key"]
            pk_registries[table_name] = [row[pk_col] for row in rows]
        
        return rows
    
    def _apply_quality_injections(
        self,
        data: Dict[str, list],
        quality_config: Dict[str, Any],
    ) -> Dict[str, list]:
        """Apply data quality injections (nulls, duplicates, etc.)."""
        # This will be implemented when quality module is created
        # For now, return data unchanged
        return data
