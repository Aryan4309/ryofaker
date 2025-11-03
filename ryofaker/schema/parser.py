"""
Schema Parser - JSON/YAML File Parsing
=======================================

Parses schema definition files in JSON or YAML format.
"""

import json
from pathlib import Path
from typing import Any, Dict

import yaml

from ryofaker.config import SUPPORTED_SCHEMA_FORMATS
from ryofaker.exceptions import InvalidSchemaFormatError, SchemaValidationError


class SchemaParser:
    """
    Parse schema definition files (JSON or YAML).
    
    Supports:
    - JSON files (.json)
    - YAML files (.yaml, .yml)
    - Automatic format detection based on file extension
    - Error handling for malformed files
    
    Example:
        >>> parser = SchemaParser()
        >>> schema = parser.load('customer_order.json')
        >>> print(schema.keys())  # dict_keys(['tables', 'relationships'])
    """
    
    @staticmethod
    def load(schema_path: str) -> Dict[str, Any]:
        """
        Load schema from file.
        
        Args:
            schema_path: Path to schema file (.json, .yaml, or .yml)
        
        Returns:
            dict: Parsed schema dictionary
        
        Raises:
            FileNotFoundError: If schema file doesn't exist
            InvalidSchemaFormatError: If file format is not supported
            SchemaValidationError: If file content is malformed
        
        Example:
            >>> schema = SchemaParser.load('ecommerce.json')
        """
        path = Path(schema_path)
        
        # Check if file exists
        if not path.exists():
            raise FileNotFoundError(f"Schema file not found: {schema_path}")
        
        # Get file extension
        extension = path.suffix.lower()
        
        # Validate format
        if extension not in [f".{fmt}" for fmt in SUPPORTED_SCHEMA_FORMATS]:
            raise InvalidSchemaFormatError(
                f"Unsupported schema format: {extension}",
                format=extension.lstrip("."),
                supported_formats=SUPPORTED_SCHEMA_FORMATS,
            )
        
        # Parse file based on format
        try:
            with open(path, "r", encoding="utf-8") as f:
                if extension == ".json":
                    return json.load(f)
                elif extension in [".yaml", ".yml"]:
                    return yaml.safe_load(f)
        except json.JSONDecodeError as e:
            raise SchemaValidationError(
                f"Invalid JSON in schema file: {e}",
                schema_path=schema_path,
                errors=[str(e)],
            )
        except yaml.YAMLError as e:
            raise SchemaValidationError(
                f"Invalid YAML in schema file: {e}",
                schema_path=schema_path,
                errors=[str(e)],
            )
        except Exception as e:
            raise SchemaValidationError(
                f"Error reading schema file: {e}",
                schema_path=schema_path,
                errors=[str(e)],
            )
    
    @staticmethod
    def parse_string(schema_str: str, format: str = "json") -> Dict[str, Any]:
        """
        Parse schema from string.
        
        Args:
            schema_str: Schema content as string
            format: Format of the string ('json' or 'yaml')
        
        Returns:
            dict: Parsed schema dictionary
        
        Raises:
            InvalidSchemaFormatError: If format is not supported
            SchemaValidationError: If content is malformed
        
        Example:
            >>> schema_json = '{"tables": {"users": {...}}}'
            >>> schema = SchemaParser.parse_string(schema_json, format='json')
        """
        if format not in SUPPORTED_SCHEMA_FORMATS:
            raise InvalidSchemaFormatError(
                f"Unsupported schema format: {format}",
                format=format,
                supported_formats=SUPPORTED_SCHEMA_FORMATS,
            )
        
        try:
            if format == "json":
                return json.loads(schema_str)
            elif format in ["yaml", "yml"]:
                return yaml.safe_load(schema_str)
        except json.JSONDecodeError as e:
            raise SchemaValidationError(
                f"Invalid JSON: {e}",
                errors=[str(e)],
            )
        except yaml.YAMLError as e:
            raise SchemaValidationError(
                f"Invalid YAML: {e}",
                errors=[str(e)],
            )
    
    @staticmethod
    def extract_tables(schema: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """
        Extract table definitions from schema.
        
        Args:
            schema: Parsed schema dictionary
        
        Returns:
            dict: Dictionary of table_name → table_spec
        
        Example:
            >>> tables = SchemaParser.extract_tables(schema)
            >>> print(tables.keys())  # dict_keys(['customers', 'orders'])
        """
        return schema.get("tables", {})
    
    @staticmethod
    def extract_relationships(schema: Dict[str, Any]) -> list:
        """
        Extract relationship definitions from schema.
        
        Args:
            schema: Parsed schema dictionary
        
        Returns:
            list: List of relationship specifications
        
        Example:
            >>> rels = SchemaParser.extract_relationships(schema)
            >>> print(rels[0])  # {'parent': 'customers', 'child': 'orders'}
        """
        return schema.get("relationships", [])
    
    @staticmethod
    def extract_quality_config(schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract data quality configuration from schema.
        
        Args:
            schema: Parsed schema dictionary
        
        Returns:
            dict: Quality configuration (nulls, duplicates, etc.)
        
        Example:
            >>> quality = SchemaParser.extract_quality_config(schema)
            >>> print(quality)  # {'inject_nulls': {...}, 'inject_duplicates': {...}}
        """
        return schema.get("quality", {})
