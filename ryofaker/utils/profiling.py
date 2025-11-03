"""
Dataset Profiling
=================

Statistical profiling and analysis of generated datasets.
"""

from typing import Any, Dict

import pandas as pd


class DataProfiler:
    """
    Dataset profiling and statistics.
    
    Features:
    - Statistical summary
    - Distribution analysis
    - Cardinality metrics
    - Memory usage analysis
    - Data quality metrics
    
    Example:
        >>> from ryofaker.utils import DataProfiler
        >>> 
        >>> profiler = DataProfiler()
        >>> 
        >>> # Profile DataFrame
        >>> profile = profiler.profile(df)
        >>> 
        >>> # Get column statistics
        >>> stats = profiler.column_stats(df, 'age')
    """
    
    def __init__(self):
        """Initialize data profiler."""
        pass
    
    def profile(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate comprehensive data profile.
        
        Args:
            data: DataFrame to profile
        
        Returns:
            dict: Profile report
        
        Example:
            >>> profile = profiler.profile(df)
            >>> print(profile['row_count'])
        """
        profile = {
            'row_count': len(data),
            'column_count': len(data.columns),
            'memory_usage_mb': data.memory_usage(deep=True).sum() / 1024 / 1024,
            'columns': {},
        }
        
        # Profile each column
        for col in data.columns:
            profile['columns'][col] = self.column_stats(data, col)
        
        return profile
    
    def column_stats(self, data: pd.DataFrame, column: str) -> Dict[str, Any]:
        """
        Get statistics for a single column.
        
        Args:
            data: DataFrame
            column: Column name
        
        Returns:
            dict: Column statistics
        
        Example:
            >>> stats = profiler.column_stats(df, 'age')
        """
        col_data = data[column]
        
        stats = {
            'dtype': str(col_data.dtype),
            'null_count': int(col_data.isna().sum()),
            'null_percentage': float(col_data.isna().sum() / len(col_data) * 100),
            'unique_count': int(col_data.nunique()),
            'cardinality': float(col_data.nunique() / len(col_data)),
        }
        
        # Numeric statistics
        if pd.api.types.is_numeric_dtype(col_data):
            stats.update({
                'min': float(col_data.min()),
                'max': float(col_data.max()),
                'mean': float(col_data.mean()),
                'median': float(col_data.median()),
                'std': float(col_data.std()),
            })
        
        # String statistics
        elif pd.api.types.is_string_dtype(col_data):
            non_null = col_data.dropna()
            if len(non_null) > 0:
                stats.update({
                    'min_length': int(non_null.str.len().min()),
                    'max_length': int(non_null.str.len().max()),
                    'avg_length': float(non_null.str.len().mean()),
                })
        
        return stats
    
    def distribution(self, data: pd.DataFrame, column: str, bins: int = 10) -> Dict[str, Any]:
        """
        Get distribution information for column.
        
        Args:
            data: DataFrame
            column: Column name
            bins: Number of bins for numeric data
        
        Returns:
            dict: Distribution info
        
        Example:
            >>> dist = profiler.distribution(df, 'age', bins=10)
        """
        col_data = data[column]
        
        if pd.api.types.is_numeric_dtype(col_data):
            # Histogram
            counts, bin_edges = pd.cut(col_data, bins=bins, retbins=True)
            return {
                'type': 'numeric',
                'histogram': counts.value_counts().to_dict(),
            }
        else:
            # Value counts
            return {
                'type': 'categorical',
                'value_counts': col_data.value_counts().head(20).to_dict(),
            }
    
    def __repr__(self) -> str:
        """String representation."""
        return "<DataProfiler>"
