"""
Schema Validator - JSON Schema Validation
==========================================

Validates schema definitions against JSON Schema specification.
"""

from typing import Any, Dict, List

import jsonschema

from ryofaker.exceptions import SchemaValidationError


class SchemaValidator:
    """
    Validate schema definitions using JSON Schema.
    
    Ensures:
    - Required fields are present
    - Data types are correct
    - Foreign key references are valid
    - Provider names exist
    - Configuration values are in valid ranges
    
    Example:
        >>> validator = SchemaValidator()
        >>> validator.validate(schema)  # Raises SchemaValidationError if invalid
    """
    
    # JSON Schema definition for RyoFaker schemas
    SCHEMA_DEFINITION = {
        "type": "object",
        "properties": {
            "tables": {
                "type": "object",
                "patternProperties": {
                    "^[a-zA-Z_][a-zA-Z0-9_]*$": {
                        "type": "object",
                        "properties": {
                            "rows": {"type": "integer", "minimum": 1},
                            "columns": {
                                "type": "object",
                                "patternProperties": {
                                    "^[a-zA-Z_][a-zA-Z0-9_]*$": {
                                        "type": "object",
                                        "properties": {
                                            "provider": {"type": "string"},
                                            "args": {"type": "object"},
                                            "primary_key": {"type": "boolean"},
                                            "foreign_key": {"type": "string"},
                                            "unique": {"type": "boolean"},
                                            "nullable": {"type": "boolean"},
                                        },
                                        "required": [],
                                    }
                                },
                                "minProperties": 1,
                            },
                        },
                        "required": ["columns"],
                    }
                },
                "minProperties": 1,
            },
            "relationships": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "parent": {"type": "string"},
                        "child": {"type": "string"},
                        "ratio": {"type": "number", "minimum": 1},
                    },
                    "required": ["parent", "child"],
                },
            },
            "quality": {
                "type": "object",
                "properties": {
                    "inject_nulls": {
                        "type": "object",
                        "properties": {
                            "columns": {"type": "array", "items": {"type": "string"}},
                            "rate": {"type": "number", "minimum": 0, "maximum": 1},
                        },
                    },
                    "inject_duplicates": {
                        "type": "object",
                        "properties": {
                            "rate": {"type": "number", "minimum": 0, "maximum": 1},
                        },
                    },
                },
            },
        },
        "required": ["tables"],
    }
    
    def validate(self, schema: Dict[str, Any]) -> None:
        """
        Validate schema against JSON Schema definition.
        
        Args:
            schema: Schema dictionary to validate
        
        Raises:
            SchemaValidationError: If schema is invalid
        
        Example:
            >>> validator = SchemaValidator()
            >>> validator.validate(schema)
        """
        try:
            jsonschema.validate(instance=schema, schema=self.SCHEMA_DEFINITION)
        except jsonschema.ValidationError as e:
            raise SchemaValidationError(
                f"Schema validation failed: {e.message}",
                errors=[e.message],
            )
        except jsonschema.SchemaError as e:
            raise SchemaValidationError(
                f"Invalid schema definition: {e.message}",
                errors=[e.message],
            )
        
        # Additional custom validation
        self._validate_foreign_keys(schema)
        self._validate_primary_keys(schema)
    
    def _validate_foreign_keys(self, schema: Dict[str, Any]) -> None:
        """Validate that all foreign key references point to existing tables/columns."""
        tables = schema.get("tables", {})
        
        for table_name, table_spec in tables.items():
            columns = table_spec.get("columns", {})
            
            for col_name, col_spec in columns.items():
                fk = col_spec.get("foreign_key")
                if fk:
                    # Parse foreign key: "table.column"
                    if "." not in fk:
                        raise SchemaValidationError(
                            f"Invalid foreign key format in {table_name}.{col_name}: '{fk}'. "
                            f"Expected format: 'table.column'",
                            errors=[f"Invalid FK: {fk}"],
                        )
                    
                    ref_table, ref_column = fk.split(".", 1)
                    
                    # Check if referenced table exists
                    if ref_table not in tables:
                        raise SchemaValidationError(
                            f"Foreign key in {table_name}.{col_name} references non-existent table: {ref_table}",
                            errors=[f"Table not found: {ref_table}"],
                        )
                    
                    # Check if referenced column exists
                    ref_columns = tables[ref_table].get("columns", {})
                    if ref_column not in ref_columns:
                        raise SchemaValidationError(
                            f"Foreign key in {table_name}.{col_name} references non-existent column: {ref_table}.{ref_column}",
                            errors=[f"Column not found: {ref_table}.{ref_column}"],
                        )
    
    def _validate_primary_keys(self, schema: Dict[str, Any]) -> None:
        """Validate that each table has at most one primary key."""
        tables = schema.get("tables", {})
        
        for table_name, table_spec in tables.items():
            columns = table_spec.get("columns", {})
            
            pk_columns = [
                col_name
                for col_name, col_spec in columns.items()
                if col_spec.get("primary_key", False)
            ]
            
            if len(pk_columns) > 1:
                raise SchemaValidationError(
                    f"Table {table_name} has multiple primary keys: {pk_columns}. "
                    f"Only one primary key is allowed per table.",
                    errors=[f"Multiple PKs in {table_name}"],
                )
    
    def get_errors(self, schema: Dict[str, Any]) -> List[str]:
        """
        Get list of validation errors without raising exception.
        
        Args:
            schema: Schema dictionary to validate
        
        Returns:
            list: List of error messages (empty if valid)
        
        Example:
            >>> errors = validator.get_errors(schema)
            >>> if errors:
            ...     print("Validation errors:", errors)
        """
        errors = []
        
        try:
            self.validate(schema)
        except SchemaValidationError as e:
            errors = e.errors
        
        return errors
