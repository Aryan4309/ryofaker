"""
Parquet Emitter - Parquet File Output
======================================

Write data to Parquet files.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import pandas as pd


class ParquetEmitter:
    """
    Write data to Parquet files.
    
    Features:
    - Efficient columnar storage
    - Compression (snappy, gzip, brotli)
    - Partitioning support
    - Schema preservation
    
    Example:
        >>> emitter = ParquetEmitter()
        >>> 
        >>> # Write single table
        >>> emitter.emit(data, output='customers.parquet')
        >>> 
        >>> # Write multiple tables
        >>> emitter.emit({
        ...     'customers': [...],
        ...     'orders': [...],
        ... }, output='output_dir/')
    """
    
    def emit(
        self,
        data: Union[List[Dict], Dict[str, List[Dict]]],
        output: str,
        compression: str = 'snappy',
        partition_cols: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> str:
        """
        Write data to Parquet file(s).
        
        Args:
            data: Data to write
            output: Output file path or directory
            compression: Compression codec ('snappy', 'gzip', 'brotli', 'none')
            partition_cols: Columns to partition by
            **kwargs: Additional pandas to_parquet parameters
        
        Returns:
            str: Output path
        
        Example:
            >>> emitter.emit(data, output='data.parquet', compression='gzip')
        """
        output_path = Path(output)
        
        # Single table
        if isinstance(data, list):
            df = pd.DataFrame(data)
            self._write_parquet(df, output_path, compression, partition_cols, **kwargs)
            return str(output_path)
        
        # Multiple tables
        elif isinstance(data, dict):
            output_path.mkdir(parents=True, exist_ok=True)
            
            for table_name, table_data in data.items():
                df = pd.DataFrame(table_data)
                table_path = output_path / f"{table_name}.parquet"
                self._write_parquet(df, table_path, compression, partition_cols, **kwargs)
            
            return str(output_path)
        
        else:
            raise ValueError(f"Unsupported data type: {type(data)}")
    
    def _write_parquet(
        self,
        df: pd.DataFrame,
        path: Path,
        compression: str,
        partition_cols: Optional[List[str]],
        **kwargs: Any,
    ) -> None:
        """Write DataFrame to Parquet file."""
        df.to_parquet(
            path,
            compression=compression,
            partition_cols=partition_cols,
            index=False,
            **kwargs,
        )
    
    def __repr__(self) -> str:
        """String representation."""
        return "<ParquetEmitter(format=parquet)>"
