"""
RyoFaker Emitters Module
========================

Output format emitters for generated data.

This module provides emitters for:
- Pandas DataFrames
- PySpark DataFrames
- Parquet files
- CSV files
- JSON/JSONL files
- SQL INSERT statements
- Cloud storage (OCI/Azure/AWS S3)

Example:
    >>> from ryofaker.emitters import get_emitter
    >>> 
    >>> # Get emitter for desired format
    >>> emitter = get_emitter('pandas')
    >>> df = emitter.emit(data)
    >>> 
    >>> # Write to Parquet
    >>> emitter = get_emitter('parquet')
    >>> emitter.emit(data, output='data.parquet')
"""

from typing import Any

from ryofaker.emitters.csv_emitter import CSVEmitter
from ryofaker.emitters.json_emitter import JSONEmitter
from ryofaker.emitters.pandas_emitter import DataFrameEmitter
from ryofaker.emitters.parquet_emitter import ParquetEmitter
from ryofaker.emitters.sql_emitter import SQLEmitter

# Optional emitters (require additional dependencies)
try:
    from ryofaker.emitters.pyspark_emitter import PySparkEmitter
    PYSPARK_AVAILABLE = True
except ImportError:
    PYSPARK_AVAILABLE = False

try:
    from ryofaker.emitters.cloud_emitter import CloudEmitter
    CLOUD_AVAILABLE = True
except ImportError:
    CLOUD_AVAILABLE = False

from ryofaker.exceptions import InvalidOutputFormatError

__all__ = (
    "get_emitter",
    "DataFrameEmitter",
    "ParquetEmitter",
    "CSVEmitter",
    "JSONEmitter",
    "SQLEmitter",
)

if PYSPARK_AVAILABLE:
    __all__ += ("PySparkEmitter",)

if CLOUD_AVAILABLE:
    __all__ += ("CloudEmitter",)


def get_emitter(format: str) -> Any:
    """
    Get emitter instance for specified format.
    
    Args:
        format: Output format ('pandas', 'pyspark', 'parquet', 'csv', 'json', 'sql', 'cloud')
    
    Returns:
        Emitter instance
    
    Raises:
        InvalidOutputFormatError: If format is not supported
    
    Example:
        >>> emitter = get_emitter('pandas')
        >>> df = emitter.emit(data)
    """
    format_lower = format.lower()
    
    if format_lower in ('pandas', 'dataframe', 'df'):
        return DataFrameEmitter()
    
    elif format_lower in ('pyspark', 'spark'):
        if not PYSPARK_AVAILABLE:
            raise InvalidOutputFormatError(
                f"PySpark not available. Install with: pip install pyspark",
                format=format,
            )
        return PySparkEmitter()
    
    elif format_lower == 'parquet':
        return ParquetEmitter()
    
    elif format_lower == 'csv':
        return CSVEmitter()
    
    elif format_lower in ('json', 'jsonl'):
        return JSONEmitter()
    
    elif format_lower == 'sql':
        return SQLEmitter()
    
    elif format_lower in ('cloud', 'oci', 'azure', 's3', 'aws'):
        if not CLOUD_AVAILABLE:
            raise InvalidOutputFormatError(
                f"Cloud storage clients not available. Install with: pip install oci boto3 azure-storage-blob",
                format=format,
            )
        return CloudEmitter()
    
    else:
        raise InvalidOutputFormatError(
            f"Unsupported output format: {format}",
            format=format,
            supported_formats=['pandas', 'pyspark', 'parquet', 'csv', 'json', 'sql', 'cloud'],
        )
