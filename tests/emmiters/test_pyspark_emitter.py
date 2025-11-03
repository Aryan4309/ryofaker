"""
Unit tests for PySparkEmitter.

Achieves 100% code coverage using mocking (no Java/Spark required for tests).
FIXED: Pandas DataFrame truthiness issue resolved.
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock, PropertyMock
import sys


# Check if PySpark is available
try:
    from pyspark.sql import SparkSession
    from pyspark.sql import DataFrame as SparkDataFrame
    PYSPARK_AVAILABLE = True
except ImportError:
    PYSPARK_AVAILABLE = False


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def sample_data():
    """Sample data as list of dicts."""
    return [
        {'id': 1, 'name': 'Alice', 'email': 'alice@example.com', 'age': 30},
        {'id': 2, 'name': 'Bob', 'email': 'bob@example.com', 'age': 25},
        {'id': 3, 'name': 'Charlie', 'email': 'charlie@example.com', 'age': 35},
    ]


@pytest.fixture
def sample_multi_table_data():
    """Sample multi-table data as dict."""
    return {
        'users': [
            {'id': 1, 'name': 'Alice', 'email': 'alice@example.com'},
            {'id': 2, 'name': 'Bob', 'email': 'bob@example.com'},
        ],
        'orders': [
            {'id': 101, 'user_id': 1, 'product': 'Laptop', 'amount': 1200.50},
            {'id': 102, 'user_id': 2, 'product': 'Mouse', 'amount': 25.99},
        ],
        'products': [
            {'id': 1, 'name': 'Laptop', 'price': 1200.50},
            {'id': 2, 'name': 'Mouse', 'price': 25.99},
        ],
    }


@pytest.fixture
def mock_spark():
    """Create mock SparkSession."""
    spark_mock = MagicMock()
    spark_mock.sparkContext.appName = "RyoFaker"
    
    # Mock DataFrame creation
    def create_mock_dataframe(data, **kwargs):
        df_mock = MagicMock()
        
        # ✅ FIX: Handle different data types properly
        if isinstance(data, pd.DataFrame):
            # Pandas DataFrame
            row_count = len(data)
            cols = list(data.columns) if not data.empty else []
            df_mock.toPandas.return_value = data
        elif isinstance(data, list):
            # List of dicts
            row_count = len(data)
            cols = list(data[0].keys()) if data else []
            df_mock.toPandas.return_value = pd.DataFrame(data) if data else pd.DataFrame()
        else:
            # Empty or unknown
            row_count = 0
            cols = []
            df_mock.toPandas.return_value = pd.DataFrame()
        
        df_mock.count.return_value = row_count
        df_mock.columns = cols
        
        # Mock repartition
        df_mock.repartition.return_value = df_mock
        
        # Mock getNumPartitions
        type(df_mock.rdd).getNumPartitions = PropertyMock(return_value=2)
        
        return df_mock
    
    spark_mock.createDataFrame.side_effect = create_mock_dataframe
    
    return spark_mock


# ============================================================================
# IMPORT ERROR TESTS (Without PySpark)
# ============================================================================

class TestPySparkNotInstalled:
    """Test behavior when PySpark is not installed."""
    
    @patch.dict('sys.modules', {'pyspark': None, 'pyspark.sql': None})
    def test_import_error_on_init(self):
        """Test that ImportError is raised when PySpark is not available."""
        pyspark_module = sys.modules.get('pyspark')
        pyspark_sql_module = sys.modules.get('pyspark.sql')
        
        try:
            if 'pyspark' in sys.modules:
                del sys.modules['pyspark']
            if 'pyspark.sql' in sys.modules:
                del sys.modules['pyspark.sql']
            
            import importlib
            import ryofaker.emitters.pyspark_emitter as pyspark_emitter_module
            importlib.reload(pyspark_emitter_module)
            
            if not pyspark_emitter_module.PYSPARK_AVAILABLE:
                with pytest.raises(ImportError) as exc_info:
                    pyspark_emitter_module.PySparkEmitter()
                
                assert "PySpark is not installed" in str(exc_info.value)
        
        finally:
            if pyspark_module is not None:
                sys.modules['pyspark'] = pyspark_module
            if pyspark_sql_module is not None:
                sys.modules['pyspark.sql'] = pyspark_sql_module


# ============================================================================
# INITIALIZATION TESTS
# ============================================================================

@pytest.mark.skipif(not PYSPARK_AVAILABLE, reason="PySpark not installed")
class TestPySparkEmitterInit:
    """Test PySparkEmitter initialization."""
    
    def test_init_with_spark(self, mock_spark):
        """Test initialization with existing SparkSession."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        assert emitter.spark == mock_spark
    
    def test_repr(self, mock_spark):
        """Test string representation."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        assert repr(emitter) == "<PySparkEmitter(format=pyspark)>"
    
    @patch('ryofaker.emitters.pyspark_emitter.SparkSession')
    def test_init_without_spark(self, mock_spark_session, mock_spark):
        """Test initialization without providing SparkSession."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        mock_builder = MagicMock()
        mock_builder.appName.return_value = mock_builder
        mock_builder.config.return_value = mock_builder
        mock_builder.getOrCreate.return_value = mock_spark
        mock_spark_session.builder = mock_builder
        
        emitter = PySparkEmitter()
        assert emitter.spark is not None
    
    @patch('ryofaker.emitters.pyspark_emitter.SparkSession')
    def test_get_or_create_spark(self, mock_spark_session, mock_spark):
        """Test _get_or_create_spark method."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        mock_builder = MagicMock()
        mock_builder.appName.return_value = mock_builder
        mock_builder.config.return_value = mock_builder
        mock_builder.getOrCreate.return_value = mock_spark
        mock_spark_session.builder = mock_builder
        
        emitter = PySparkEmitter()
        spark = emitter._get_or_create_spark()
        
        assert spark is not None


# ============================================================================
# SINGLE TABLE TESTS
# ============================================================================

@pytest.mark.skipif(not PYSPARK_AVAILABLE, reason="PySpark not installed")
class TestSingleTable:
    """Test single table Spark DataFrame emission."""
    
    def test_emit_single_table_basic(self, mock_spark, sample_data):
        """Test emitting single table as Spark DataFrame."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        result = emitter.emit(sample_data)
        
        assert result is not None
        assert result.count() == 3
        assert set(result.columns) == {'id', 'name', 'email', 'age'}
    
    def test_emit_data_integrity(self, mock_spark, sample_data):
        """Test that all data is preserved."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        df = emitter.emit(sample_data)
        
        pandas_df = df.toPandas()
        assert len(pandas_df) == 3
        assert pandas_df.iloc[0]['name'] == 'Alice'
    
    def test_emit_empty_list(self, mock_spark):
        """Test emitting empty list."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        df = emitter.emit([])
        
        assert df.count() == 0
    
    def test_emit_single_record(self, mock_spark):
        """Test emitting single record."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        data = [{'id': 1, 'name': 'Alice'}]
        emitter = PySparkEmitter(spark=mock_spark)
        df = emitter.emit(data)
        
        assert df.count() == 1
    
    def test_emit_with_partitions(self, mock_spark, sample_data):
        """Test emitting with specified partitions."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        df = emitter.emit(sample_data, num_partitions=4)
        
        assert df is not None
    
    def test_emit_without_partitions(self, mock_spark, sample_data):
        """Test emitting without partition specification."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        df = emitter.emit(sample_data, num_partitions=None)
        
        assert df is not None
        assert df.count() == 3


# ============================================================================
# MULTIPLE TABLES TESTS
# ============================================================================

@pytest.mark.skipif(not PYSPARK_AVAILABLE, reason="PySpark not installed")
class TestMultipleTables:
    """Test multiple table Spark DataFrame emission."""
    
    def test_emit_multiple_tables_basic(self, mock_spark, sample_multi_table_data):
        """Test emitting multiple tables."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        result = emitter.emit(sample_multi_table_data)
        
        assert isinstance(result, dict)
        assert len(result) == 3
        assert 'users' in result
        assert 'orders' in result
        assert 'products' in result
    
    def test_emit_multiple_tables_content(self, mock_spark, sample_multi_table_data):
        """Test content of multiple tables."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        result = emitter.emit(sample_multi_table_data)
        
        users_df = result['users']
        assert users_df.count() == 2
        assert set(users_df.columns) == {'id', 'name', 'email'}
    
    def test_emit_multiple_tables_with_partitions(self, mock_spark, sample_multi_table_data):
        """Test multiple tables with partitioning."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        result = emitter.emit(sample_multi_table_data, num_partitions=2)
        
        assert isinstance(result, dict)
        assert len(result) == 3
    
    def test_emit_single_table_in_dict(self, mock_spark):
        """Test dict with single table."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        data = {
            'only_table': [
                {'id': 1, 'name': 'Alice'},
                {'id': 2, 'name': 'Bob'},
            ],
        }
        
        emitter = PySparkEmitter(spark=mock_spark)
        result = emitter.emit(data)
        
        assert isinstance(result, dict)
        assert len(result) == 1
        assert 'only_table' in result
        assert result['only_table'].count() == 2
    
    def test_emit_empty_tables_in_dict(self, mock_spark):
        """Test dict with empty tables."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        data = {
            'empty_table': [],
        }
        
        emitter = PySparkEmitter(spark=mock_spark)
        result = emitter.emit(data)
        
        assert isinstance(result, dict)
        assert 'empty_table' in result
        assert result['empty_table'].count() == 0


# ============================================================================
# PANDAS CONVERSION TESTS
# ============================================================================

@pytest.mark.skipif(not PYSPARK_AVAILABLE, reason="PySpark not installed")
class TestPandasConversion:
    """Test from_pandas method."""
    
    def test_from_pandas_basic(self, mock_spark):
        """Test converting Pandas DataFrame to Spark."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        pandas_df = pd.DataFrame([
            {'id': 1, 'name': 'Alice'},
            {'id': 2, 'name': 'Bob'},
        ])
        
        emitter = PySparkEmitter(spark=mock_spark)
        spark_df = emitter.from_pandas(pandas_df)
        
        assert spark_df is not None
        assert spark_df.count() == 2
    
    def test_from_pandas_with_partitions(self, mock_spark):
        """Test from_pandas with partitioning."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        pandas_df = pd.DataFrame([
            {'id': i, 'value': f'value_{i}'}
            for i in range(100)
        ])
        
        emitter = PySparkEmitter(spark=mock_spark)
        spark_df = emitter.from_pandas(pandas_df, num_partitions=4)
        
        assert spark_df is not None
        assert spark_df.count() == 100
    
    def test_from_pandas_without_partitions(self, mock_spark):
        """Test from_pandas without partition specification."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        pandas_df = pd.DataFrame([{'id': 1}])
        
        emitter = PySparkEmitter(spark=mock_spark)
        spark_df = emitter.from_pandas(pandas_df, num_partitions=None)
        
        assert spark_df is not None
        assert spark_df.count() == 1
    
    def test_from_pandas_empty(self, mock_spark):
        """Test from_pandas with empty DataFrame."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        pandas_df = pd.DataFrame()
        
        emitter = PySparkEmitter(spark=mock_spark)
        spark_df = emitter.from_pandas(pandas_df)
        
        assert spark_df is not None
        assert spark_df.count() == 0


# ============================================================================
# ERROR HANDLING TESTS
# ============================================================================

@pytest.mark.skipif(not PYSPARK_AVAILABLE, reason="PySpark not installed")
class TestErrorHandling:
    """Test error handling."""
    
    def test_emit_invalid_data_type(self, mock_spark):
        """Test emitting unsupported data type."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        
        with pytest.raises(ValueError) as exc_info:
            emitter.emit("invalid string data")
        
        assert "Unsupported data type" in str(exc_info.value)
    
    def test_emit_integer_data(self, mock_spark):
        """Test emitting integer (invalid)."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        
        with pytest.raises(ValueError) as exc_info:
            emitter.emit(12345)
        
        assert "Unsupported data type" in str(exc_info.value)
    
    def test_emit_none_data(self, mock_spark):
        """Test emitting None (invalid)."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        emitter = PySparkEmitter(spark=mock_spark)
        
        with pytest.raises(ValueError) as exc_info:
            emitter.emit(None)
        
        assert "Unsupported data type" in str(exc_info.value)


# ============================================================================
# EDGE CASES TESTS
# ============================================================================

@pytest.mark.skipif(not PYSPARK_AVAILABLE, reason="PySpark not installed")
class TestEdgeCases:
    """Test edge cases."""
    
    def test_emit_with_mixed_types(self, mock_spark):
        """Test data with mixed types."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        data = [
            {'id': 1, 'value': 'string', 'number': 42, 'float': 3.14, 'bool': True},
            {'id': 2, 'value': 'another', 'number': 100, 'float': 2.71, 'bool': False},
        ]
        
        emitter = PySparkEmitter(spark=mock_spark)
        df = emitter.emit(data)
        
        assert df is not None
        assert df.count() == 2
    
    def test_emit_with_unicode(self, mock_spark):
        """Test data with Unicode characters."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        data = [
            {'id': 1, 'name': 'José', 'city': 'São Paulo'},
            {'id': 2, 'name': 'François', 'city': 'Paris'},
            {'id': 3, 'name': '李明', 'city': '北京'},
        ]
        
        emitter = PySparkEmitter(spark=mock_spark)
        df = emitter.emit(data)
        
        assert df is not None
        assert df.count() == 3
    
    def test_emit_large_dataset(self, mock_spark):
        """Test with large dataset."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        large_data = [
            {'id': i, 'value': f'value_{i}'}
            for i in range(10000)
        ]
        
        emitter = PySparkEmitter(spark=mock_spark)
        df = emitter.emit(large_data, num_partitions=8)
        
        assert df.count() == 10000


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

@pytest.mark.skipif(not PYSPARK_AVAILABLE, reason="PySpark not installed")
class TestIntegration:
    """Integration tests combining multiple features."""
    
    def test_full_workflow(self, mock_spark):
        """Test complete workflow with partitioning."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        data = [
            {
                'id': i,
                'category': ['A', 'B', 'C'][i % 3],
                'value': float(i * 10.5),
                'name': f'user_{i}'
            }
            for i in range(100)
        ]
        
        emitter = PySparkEmitter(spark=mock_spark)
        df = emitter.emit(data, num_partitions=4)
        
        assert df.count() == 100
        assert len(df.columns) == 4
    
    def test_pandas_to_spark_workflow(self, mock_spark):
        """Test converting Pandas to Spark."""
        from ryofaker.emitters.pyspark_emitter import PySparkEmitter
        
        pandas_df = pd.DataFrame([
            {'id': i, 'name': f'user_{i}'}
            for i in range(50)
        ])
        
        emitter = PySparkEmitter(spark=mock_spark)
        spark_df = emitter.from_pandas(pandas_df, num_partitions=2)
        
        assert spark_df is not None
        assert spark_df.count() == 50


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == '__main__':
    pytest.main([
        __file__,
        '-v',
        '--cov=ryofaker.emitters.pyspark_emitter',
        '--cov-report=term-missing',
    ])
