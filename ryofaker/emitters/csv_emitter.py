"""
CSV Emitter - CSV File Output
==============================

Write data to CSV files.
"""

from pathlib import Path
from typing import Any, Dict, List, Union

import pandas as pd


class CSVEmitter:
    """
    Write data to CSV files.
    
    Features:
    - Standard CSV format
    - Custom delimiters
    - Header options
    - Encoding support
    
    Example:
        >>> emitter = CSVEmitter()
        >>>
        >>> # Write single table
        >>> emitter.emit(data, output='customers.csv')
        >>>
        >>> # Write with custom delimiter
        >>> emitter.emit(data, output='data.tsv', sep='\\t')
    """

    def emit(
        self,
        data: Union[List[Dict], Dict[str, List[Dict]]],
        output: str,
        sep: str = ',',
        encoding: str = 'utf-8',
        **kwargs: Any,
    ) -> str:
        """
        Write data to CSV file(s).
        
        Args:
            data: Data to write
            output: Output file path or directory
            sep: Column separator (default: ',')
            encoding: File encoding (default: 'utf-8')
            **kwargs: Additional pandas to_csv parameters
        
        Returns:
            str: Output path
        
        Example:
            >>> emitter.emit(data, output='data.csv', sep=',', encoding='utf-8')
        """
        output_path = Path(output)

        # Single table
        if isinstance(data, list):
            df = pd.DataFrame(data)
            self._write_csv(df, output_path, sep, encoding, **kwargs)
            return str(output_path)

        # Multiple tables
        elif isinstance(data, dict):
            output_path.mkdir(parents=True, exist_ok=True)

            for table_name, table_data in data.items():
                df = pd.DataFrame(table_data)
                table_path = output_path / f"{table_name}.csv"
                self._write_csv(df, table_path, sep, encoding, **kwargs)

            return str(output_path)

        else:
            raise ValueError(f"Unsupported data type: {type(data)}")

    def _write_csv(
        self,
        df: pd.DataFrame,
        path: Path,
        sep: str,
        encoding: str,
        **kwargs: Any,
    ) -> None:
        """Write DataFrame to CSV file."""
        df.to_csv(
            path,
            sep=sep,
            encoding=encoding,
            index=False,
            **kwargs,
        )

    def __repr__(self) -> str:
        """String representation."""
        return "<CSVEmitter(format=csv)>"
