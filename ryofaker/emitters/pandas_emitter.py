"""
Pandas Emitter - DataFrame Output
==================================

Emit data as Pandas DataFrames.
"""

from typing import Any, Dict, List, Union

import pandas as pd


class DataFrameEmitter:
    """
    Emit data as Pandas DataFrames.
    
    Features:
    - Single table → DataFrame
    - Multiple tables → Dict of DataFrames
    - Type inference and optimization
    - Memory-efficient dtypes
    
    Example:
        >>> emitter = DataFrameEmitter()
        >>> 
        >>> # Single table
        >>> df = emitter.emit([{'id': 1, 'name': 'Alice'}])
        >>> 
        >>> # Multiple tables
        >>> dfs = emitter.emit({
        ...     'customers': [{'id': 1, 'name': 'Alice'}],
        ...     'orders': [{'id': 1, 'customer_id': 1}],
        ... })
    """
    
    def emit(
        self,
        data: Union[List[Dict], Dict[str, List[Dict]]],
        optimize_dtypes: bool = True,
        **kwargs: Any,
    ) -> Union[pd.DataFrame, Dict[str, pd.DataFrame]]:
        """
        Emit data as Pandas DataFrame(s).
        
        Args:
            data: Single table (list of dicts) or multiple tables (dict of lists)
            optimize_dtypes: Optimize memory usage by downcasting dtypes
            **kwargs: Additional pandas DataFrame parameters
        
        Returns:
            DataFrame or dict of DataFrames
        
        Example:
            >>> df = emitter.emit([{'id': 1}, {'id': 2}])
        """
        # Single table
        if isinstance(data, list):
            return self._create_dataframe(data, optimize_dtypes, **kwargs)
        
        # Multiple tables
        elif isinstance(data, dict):
            result = {}
            for table_name, table_data in data.items():
                result[table_name] = self._create_dataframe(table_data, optimize_dtypes, **kwargs)
            return result
        
        else:
            raise ValueError(f"Unsupported data type: {type(data)}")
    
    def _create_dataframe(
        self,
        data: List[Dict],
        optimize_dtypes: bool,
        **kwargs: Any,
    ) -> pd.DataFrame:
        """Create optimized DataFrame from list of dicts."""
        if not data:
            return pd.DataFrame()
        
        df = pd.DataFrame(data, **kwargs)
        
        if optimize_dtypes:
            df = self._optimize_dtypes(df)
        
        return df
    
    def _optimize_dtypes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Optimize DataFrame memory usage by downcasting dtypes."""
        for col in df.columns:
            col_type = df[col].dtype
            
            # Optimize integers
            if col_type == 'int64':
                df[col] = pd.to_numeric(df[col], downcast='integer')
            
            # Optimize floats
            elif col_type == 'float64':
                df[col] = pd.to_numeric(df[col], downcast='float')
            
            # Convert object to category if cardinality is low
            elif col_type == 'object':
                num_unique = df[col].nunique()
                num_total = len(df[col])
                
                if num_unique / num_total < 0.5:  # Less than 50% unique
                    df[col] = df[col].astype('category')
        
        return df
    
    def get_memory_usage(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Get memory usage statistics for DataFrame.
        
        Args:
            df: DataFrame to analyze
        
        Returns:
            dict: Memory usage statistics
        
        Example:
            >>> stats = emitter.get_memory_usage(df)
            >>> print(f"Total: {stats['total_mb']} MB")
        """
        memory_usage = df.memory_usage(deep=True)
        
        return {
            'total_bytes': memory_usage.sum(),
            'total_mb': memory_usage.sum() / 1024 / 1024,
            'per_column': memory_usage.to_dict(),
            'dtypes': df.dtypes.to_dict(),
        }
    
    def __repr__(self) -> str:
        """String representation."""
        return "<DataFrameEmitter(format=pandas)>"
