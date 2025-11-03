"""
NULL Injector - Inject NULL Values for Testing
===============================================

Inject NULL values into datasets at configurable rates for testing
NULL handling, data quality checks, and ETL pipelines.
"""

import random
from typing import Any, Dict, List, Optional, Union

import pandas as pd

from ryofaker.config import DEFAULT_NULL_RATE, MAX_NULL_RATE
from ryofaker.exceptions import DataQualityError


class NullInjector:
    """
    Inject NULL values into data for quality testing.
    
    Features:
    - Configurable null rate per column
    - Pattern-based nulls (e.g., only even rows)
    - Clustered nulls (consecutive null blocks)
    - Conditional nulls (based on other columns)
    - Statistics tracking
    
    Example:
        >>> injector = NullInjector()
        >>> 
        >>> # Inject 10% nulls in 'email' column
        >>> df_nulls = injector.inject(df, columns=['email'], rate=0.1)
        >>> 
        >>> # Inject clustered nulls
        >>> df_nulls = injector.inject_clustered(df, columns=['phone'], cluster_size=5)
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize NULL injector.
        
        Args:
            seed: Random seed for reproducibility
        """
        self.seed = seed
        if seed is not None:
            random.seed(seed)
        
        # Statistics tracking
        self._stats = {
            "total_nulls_injected": 0,
            "columns_affected": set(),
        }
    
    def inject(
        self,
        data: Union[pd.DataFrame, List[Dict]],
        columns: List[str],
        rate: float = DEFAULT_NULL_RATE,
    ) -> Union[pd.DataFrame, List[Dict]]:
        """
        Inject NULL values randomly into specified columns.
        
        Args:
            data: DataFrame or list of dicts to inject nulls into
            columns: List of column names to affect
            rate: Percentage of values to set NULL (0.0 to 1.0)
        
        Returns:
            Modified data with injected nulls
        
        Raises:
            DataQualityError: If rate is invalid
        
        Example:
            >>> df = pd.DataFrame({'name': ['A', 'B', 'C'], 'age': [25, 30, 35]})
            >>> df_nulls = injector.inject(df, columns=['age'], rate=0.33)
        """
        # Validate rate
        if not 0 <= rate <= MAX_NULL_RATE:
            raise DataQualityError(
                f"NULL rate must be between 0 and {MAX_NULL_RATE}, got {rate}",
                parameter="null_rate",
                value=rate,
            )
        
        # Handle DataFrame
        if isinstance(data, pd.DataFrame):
            return self._inject_dataframe(data.copy(), columns, rate)
        
        # Handle list of dicts
        elif isinstance(data, list):
            return self._inject_list(data, columns, rate)
        
        else:
            raise DataQualityError(
                f"Unsupported data type: {type(data)}",
                parameter="data_type",
                value=type(data).__name__,
            )
    
    def _inject_dataframe(
        self,
        df: pd.DataFrame,
        columns: List[str],
        rate: float,
    ) -> pd.DataFrame:
        """Inject nulls into DataFrame."""
        for col in columns:
            if col not in df.columns:
                continue
            
            # Get number of rows to nullify
            num_rows = len(df)
            num_nulls = int(num_rows * rate)
            
            # Randomly select rows to nullify
            null_indices = random.sample(range(num_rows), num_nulls)
            
            # Set values to NULL
            df.loc[null_indices, col] = None
            
            # Update statistics
            self._stats["total_nulls_injected"] += num_nulls
            self._stats["columns_affected"].add(col)
        
        return df
    
    def _inject_list(
        self,
        data: List[Dict],
        columns: List[str],
        rate: float,
    ) -> List[Dict]:
        """Inject nulls into list of dicts."""
        data_copy = [row.copy() for row in data]
        
        for col in columns:
            # Get number of rows to nullify
            num_rows = len(data_copy)
            num_nulls = int(num_rows * rate)
            
            # Randomly select rows to nullify
            null_indices = random.sample(range(num_rows), num_nulls)
            
            # Set values to NULL
            for idx in null_indices:
                if col in data_copy[idx]:
                    data_copy[idx][col] = None
                    self._stats["total_nulls_injected"] += 1
            
            self._stats["columns_affected"].add(col)
        
        return data_copy
    
    def inject_clustered(
        self,
        data: Union[pd.DataFrame, List[Dict]],
        columns: List[str],
        cluster_size: int = 5,
        num_clusters: Optional[int] = None,
    ) -> Union[pd.DataFrame, List[Dict]]:
        """
        Inject clustered (consecutive) NULL blocks.
        
        Useful for testing:
        - Gap detection algorithms
        - Time-series interpolation
        - Streaming data with outages
        
        Args:
            data: Data to inject nulls into
            columns: Columns to affect
            cluster_size: Size of each NULL cluster
            num_clusters: Number of clusters (auto-calculated if None)
        
        Returns:
            Modified data with clustered nulls
        
        Example:
            >>> # Creates 5 consecutive NULL blocks of size 3
            >>> df_nulls = injector.inject_clustered(df, columns=['value'], cluster_size=3, num_clusters=5)
        """
        if isinstance(data, pd.DataFrame):
            return self._inject_clustered_dataframe(data.copy(), columns, cluster_size, num_clusters)
        else:
            return self._inject_clustered_list(data, columns, cluster_size, num_clusters)
    
    def _inject_clustered_dataframe(
        self,
        df: pd.DataFrame,
        columns: List[str],
        cluster_size: int,
        num_clusters: Optional[int],
    ) -> pd.DataFrame:
        """Inject clustered nulls into DataFrame."""
        num_rows = len(df)
        
        # Calculate number of clusters if not provided
        if num_clusters is None:
            num_clusters = max(1, num_rows // (cluster_size * 10))
        
        for col in columns:
            if col not in df.columns:
                continue
            
            # Generate random cluster start positions
            max_start = num_rows - cluster_size
            if max_start <= 0:
                continue
            
            cluster_starts = random.sample(range(max_start), min(num_clusters, max_start))
            
            # Apply clusters
            for start in cluster_starts:
                end = min(start + cluster_size, num_rows)
                df.loc[start:end-1, col] = None
                self._stats["total_nulls_injected"] += (end - start)
            
            self._stats["columns_affected"].add(col)
        
        return df
    
    def inject_pattern(
        self,
        data: Union[pd.DataFrame, List[Dict]],
        columns: List[str],
        pattern: str = "even",
    ) -> Union[pd.DataFrame, List[Dict]]:
        """
        Inject nulls following a pattern.
        
        Patterns:
        - 'even': NULL every even-indexed row
        - 'odd': NULL every odd-indexed row
        - 'every_n': NULL every Nth row (use inject_every_n instead)
        
        Args:
            data: Data to modify
            columns: Columns to affect
            pattern: Pattern type ('even' or 'odd')
        
        Returns:
            Modified data
        
        Example:
            >>> # NULL every even row
            >>> df_nulls = injector.inject_pattern(df, columns=['status'], pattern='even')
        """
        if isinstance(data, pd.DataFrame):
            df = data.copy()
            
            for col in columns:
                if col not in df.columns:
                    continue
                
                if pattern == "even":
                    indices = range(0, len(df), 2)
                elif pattern == "odd":
                    indices = range(1, len(df), 2)
                else:
                    raise DataQualityError(
                        f"Unknown pattern: {pattern}",
                        parameter="pattern",
                        value=pattern,
                    )
                
                df.loc[indices, col] = None
                self._stats["total_nulls_injected"] += len(indices)
                self._stats["columns_affected"].add(col)
            
            return df
        
        else:
            # List of dicts implementation
            data_copy = [row.copy() for row in data]
            
            for col in columns:
                if pattern == "even":
                    indices = range(0, len(data_copy), 2)
                elif pattern == "odd":
                    indices = range(1, len(data_copy), 2)
                
                for idx in indices:
                    if col in data_copy[idx]:
                        data_copy[idx][col] = None
                        self._stats["total_nulls_injected"] += 1
                
                self._stats["columns_affected"].add(col)
            
            return data_copy
    
    def inject_conditional(
        self,
        data: pd.DataFrame,
        column: str,
        condition_column: str,
        condition_value: Any,
    ) -> pd.DataFrame:
        """
        Inject nulls conditionally based on another column's value.
        
        Args:
            data: DataFrame to modify
            column: Column to inject nulls into
            condition_column: Column to check condition on
            condition_value: Value that triggers NULL injection
        
        Returns:
            Modified DataFrame
        
        Example:
            >>> # NULL 'phone' when 'country' is 'USA'
            >>> df_nulls = injector.inject_conditional(
            ...     df, column='phone', condition_column='country', condition_value='USA'
            ... )
        """
        df = data.copy()
        
        # Find rows matching condition
        mask = df[condition_column] == condition_value
        
        # Set column to NULL for matching rows
        df.loc[mask, column] = None
        
        num_nulls = mask.sum()
        self._stats["total_nulls_injected"] += num_nulls
        self._stats["columns_affected"].add(column)
        
        return df
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get NULL injection statistics.
        
        Returns:
            dict: Statistics about injected nulls
        
        Example:
            >>> stats = injector.get_statistics()
            >>> print(f"Injected {stats['total_nulls_injected']} nulls")
        """
        return {
            "total_nulls_injected": self._stats["total_nulls_injected"],
            "columns_affected": list(self._stats["columns_affected"]),
            "num_columns_affected": len(self._stats["columns_affected"]),
        }
    
    def reset_statistics(self) -> None:
        """Reset statistics counters."""
        self._stats = {
            "total_nulls_injected": 0,
            "columns_affected": set(),
        }
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<NullInjector(nulls_injected={self._stats['total_nulls_injected']})>"
