"""
RyoFaker Schema Module
======================

Schema-driven data generation from JSON/YAML configuration files.

This module provides:
- JSON/YAML schema parsing
- Schema validation using jsonschema
- Schema compilation to execution plans
- Built-in schema templates for common use cases

Example:
    >>> from ryofaker.schema import SchemaGenerator
    >>> from ryofaker import RyoFaker
    >>> 
    >>> rf = RyoFaker()
    >>> generator = SchemaGenerator(rf)
    >>> data = generator.generate_from_file('customer_order.json', rows=1000)
"""

from ryofaker.schema.compiler import SchemaCompiler
from ryofaker.schema.parser import SchemaParser
from ryofaker.schema.validator import SchemaValidator

# Main generator class that orchestrates parsing, validation, and compilation
from ryofaker.schema.generator import SchemaGenerator

__all__ = (
    "SchemaGenerator",
    "SchemaParser",
    "SchemaValidator",
    "SchemaCompiler",
)
