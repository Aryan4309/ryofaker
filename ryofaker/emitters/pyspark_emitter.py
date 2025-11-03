"""
PySpark Emitter - Spark DataFrame Output
=========================================

Emit data as PySpark DataFrames.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

try:
    from pyspark.sql import SparkSession
    from pyspark.sql import DataFrame as SparkDataFrame
    PYSPARK_AVAILABLE = True
except ImportError:
    PYSPARK_AVAILABLE = False


class PySparkEmitter:
    """
    Emit data as PySpark DataFrames.
    
    Features:
    - Automatic SparkSession management
    - Schema inference
    - Partition optimization
    - Conversion from Pandas
    
    Example:
        >>> emitter = PySparkEmitter()
        >>> 
        >>> # Single table
        >>> spark_df = emitter.emit([{'id': 1, 'name': 'Alice'}])
        >>> 
        >>> # Multiple tables
        >>> spark_dfs = emitter.emit({
        ...     'customers': [{'id': 1}],
        ...     'orders': [{'id': 1}],
        ... })
    """
    
    def __init__(self, spark: Optional[SparkSession] = None):
        """
        Initialize PySpark emitter.
        
        Args:
            spark: SparkSession instance (creates new if None)
        """
        if not PYSPARK_AVAILABLE:
            raise ImportError("PySpark is not installed. Install with: pip install pyspark")
        
        self.spark = spark or self._get_or_create_spark()
    
    def _get_or_create_spark(self) -> SparkSession:
        """Get existing or create new SparkSession."""
        return SparkSession.builder \
            .appName("RyoFaker") \
            .config("spark.sql.execution.arrow.pyspark.enabled", "true") \
            .getOrCreate()
    
    def emit(
        self,
        data: Union[List[Dict], Dict[str, List[Dict]]],
        num_partitions: Optional[int] = None,
        **kwargs: Any,
    ) -> Union[SparkDataFrame, Dict[str, SparkDataFrame]]:
        """
        Emit data as PySpark DataFrame(s).
        
        Args:
            data: Single table (list of dicts) or multiple tables (dict of lists)
            num_partitions: Number of partitions (default: auto)
            **kwargs: Additional Spark DataFrame parameters
        
        Returns:
            SparkDataFrame or dict of SparkDataFrames
        
        Example:
            >>> spark_df = emitter.emit(data, num_partitions=4)
        """
        # Single table
        if isinstance(data, list):
            return self._create_spark_dataframe(data, num_partitions, **kwargs)
        
        # Multiple tables
        elif isinstance(data, dict):
            result = {}
            for table_name, table_data in data.items():
                result[table_name] = self._create_spark_dataframe(table_data, num_partitions, **kwargs)
            return result
        
        else:
            raise ValueError(f"Unsupported data type: {type(data)}")
    
    def _create_spark_dataframe(
        self,
        data: List[Dict],
        num_partitions: Optional[int],
        **kwargs: Any,
    ) -> SparkDataFrame:
        """Create Spark DataFrame from list of dicts."""
        if not data:
            return self.spark.createDataFrame([], schema=None)
        
        # Create DataFrame
        df = self.spark.createDataFrame(data, **kwargs)
        
        # Repartition if specified
        if num_partitions:
            df = df.repartition(num_partitions)
        
        return df
    
    def from_pandas(
        self,
        pandas_df,
        num_partitions: Optional[int] = None,
    ) -> SparkDataFrame:
        """
        Convert Pandas DataFrame to Spark DataFrame.
        
        Args:
            pandas_df: Pandas DataFrame
            num_partitions: Number of partitions
        
        Returns:
            SparkDataFrame
        
        Example:
            >>> spark_df = emitter.from_pandas(pandas_df, num_partitions=4)
        """
        spark_df = self.spark.createDataFrame(pandas_df)
        
        if num_partitions:
            spark_df = spark_df.repartition(num_partitions)
        
        return spark_df
    
    def __repr__(self) -> str:
        """String representation."""
        return "<PySparkEmitter(format=pyspark)>"
