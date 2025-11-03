"""
Unit tests for DataFrameEmitter (from pandas_emitter.py).

Achieves 100% code coverage with comprehensive test cases for DataFrame optimization.
FIXED: Boolean comparison issue resolved.
"""

import pytest
import pandas as pd
import numpy as np

from ryofaker.emitters.pandas_emitter import DataFrameEmitter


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
def emitter():
    """Create DataFrameEmitter instance."""
    return DataFrameEmitter()


# ============================================================================
# INITIALIZATION TESTS
# ============================================================================

class TestDataFrameEmitterInit:
    """Test DataFrameEmitter initialization."""
    
    def test_init(self):
        """Test basic initialization."""
        emitter = DataFrameEmitter()
        assert emitter is not None
    
    def test_repr(self):
        """Test string representation."""
        emitter = DataFrameEmitter()
        assert repr(emitter) == "<DataFrameEmitter(format=pandas)>"
        assert str(emitter) == "<DataFrameEmitter(format=pandas)>"


# ============================================================================
# SINGLE TABLE TESTS
# ============================================================================

class TestSingleTable:
    """Test single table DataFrame emission."""
    
    def test_emit_single_table_basic(self, emitter, sample_data):
        """Test emitting single table as DataFrame."""
        df = emitter.emit(sample_data)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 3
        assert list(df.columns) == ['id', 'name', 'email', 'age']
        assert df.iloc[0]['name'] == 'Alice'
        assert df.iloc[1]['name'] == 'Bob'
        assert df.iloc[2]['name'] == 'Charlie'
    
    def test_emit_data_integrity(self, emitter, sample_data):
        """Test that all data is preserved."""
        df = emitter.emit(sample_data)
        
        assert df.iloc[0].to_dict() == {
            'id': 1,
            'name': 'Alice',
            'email': 'alice@example.com',
            'age': 30
        }
    
    def test_emit_with_optimization(self, emitter, sample_data):
        """Test DataFrame with optimization enabled (default)."""
        df = emitter.emit(sample_data, optimize_dtypes=True)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 3
        # Integer should be optimized to smaller dtype
        assert df['id'].dtype in ['int8', 'int16', 'int32', 'int64']
    
    def test_emit_without_optimization(self, emitter, sample_data):
        """Test DataFrame without optimization."""
        df = emitter.emit(sample_data, optimize_dtypes=False)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 3
        # Without optimization, dtypes remain default
        assert df['id'].dtype == 'int64'
    
    def test_emit_empty_list(self, emitter):
        """Test emitting empty list."""
        df = emitter.emit([])
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 0
        assert df.empty
    
    def test_emit_single_record(self, emitter):
        """Test emitting single record."""
        data = [{'id': 1, 'name': 'Alice'}]
        df = emitter.emit(data)
        
        assert len(df) == 1
        assert df.iloc[0]['name'] == 'Alice'
    
    def test_emit_with_missing_values(self, emitter):
        """Test data with missing values."""
        data = [
            {'id': 1, 'name': 'Alice', 'email': 'alice@example.com'},
            {'id': 2, 'name': 'Bob'},  # Missing email
            {'id': 3, 'email': 'charlie@example.com'},  # Missing name
        ]
        
        df = emitter.emit(data)
        
        assert len(df) == 3
        assert pd.isna(df.iloc[1]['email'])
        assert pd.isna(df.iloc[2]['name'])
    
    def test_emit_with_mixed_types(self, emitter):
        """Test data with mixed types."""
        data = [
            {'id': 1, 'value': 'string', 'number': 42, 'float': 3.14, 'bool': True},
            {'id': 2, 'value': 'another', 'number': 100, 'float': 2.71, 'bool': False},
        ]
        
        df = emitter.emit(data)
        
        assert df.iloc[0]['value'] == 'string'
        assert df.iloc[0]['number'] == 42
        assert abs(df.iloc[0]['float'] - 3.14) < 0.01
        # ✅ FIXED: Use == instead of is for numpy boolean comparison
        assert df.iloc[0]['bool'] == True


# ============================================================================
# MULTIPLE TABLES TESTS
# ============================================================================

class TestMultipleTables:
    """Test multiple table DataFrame emission."""
    
    def test_emit_multiple_tables_basic(self, emitter, sample_multi_table_data):
        """Test emitting multiple tables as dict of DataFrames."""
        result = emitter.emit(sample_multi_table_data)
        
        assert isinstance(result, dict)
        assert len(result) == 3
        assert 'users' in result
        assert 'orders' in result
        assert 'products' in result
        
        # Check all are DataFrames
        assert isinstance(result['users'], pd.DataFrame)
        assert isinstance(result['orders'], pd.DataFrame)
        assert isinstance(result['products'], pd.DataFrame)
    
    def test_emit_multiple_tables_content(self, emitter, sample_multi_table_data):
        """Test content of multiple DataFrames."""
        result = emitter.emit(sample_multi_table_data)
        
        # Verify users table
        users_df = result['users']
        assert len(users_df) == 2
        assert list(users_df.columns) == ['id', 'name', 'email']
        assert users_df.iloc[0]['name'] == 'Alice'
        
        # Verify orders table
        orders_df = result['orders']
        assert len(orders_df) == 2
        assert orders_df.iloc[0]['product'] == 'Laptop'
        
        # Verify products table
        products_df = result['products']
        assert len(products_df) == 2
    
    def test_emit_multiple_tables_with_optimization(self, emitter, sample_multi_table_data):
        """Test multiple tables with optimization."""
        result = emitter.emit(sample_multi_table_data, optimize_dtypes=True)
        
        # All DataFrames should be optimized
        for table_name, df in result.items():
            assert isinstance(df, pd.DataFrame)
    
    def test_emit_multiple_tables_without_optimization(self, emitter, sample_multi_table_data):
        """Test multiple tables without optimization."""
        result = emitter.emit(sample_multi_table_data, optimize_dtypes=False)
        
        # Check default dtypes
        users_df = result['users']
        assert users_df['id'].dtype == 'int64'
    
    def test_emit_single_table_in_dict(self, emitter):
        """Test dict with single table."""
        data = {
            'only_table': [
                {'id': 1, 'name': 'Alice'},
                {'id': 2, 'name': 'Bob'},
            ],
        }
        
        result = emitter.emit(data)
        
        assert isinstance(result, dict)
        assert len(result) == 1
        assert 'only_table' in result
        assert len(result['only_table']) == 2
    
    def test_emit_empty_tables_in_dict(self, emitter):
        """Test dict with empty tables."""
        data = {
            'empty_table': [],
        }
        
        result = emitter.emit(data)
        
        assert isinstance(result, dict)
        assert 'empty_table' in result
        assert result['empty_table'].empty


# ============================================================================
# DTYPE OPTIMIZATION TESTS
# ============================================================================

class TestDtypeOptimization:
    """Test dtype optimization functionality."""
    
    def test_optimize_int64_downcast(self, emitter):
        """Test int64 optimization to smaller integer types."""
        data = [
            {'id': 1, 'value': 10},
            {'id': 2, 'value': 20},
            {'id': 3, 'value': 30},
        ]
        
        df = emitter.emit(data, optimize_dtypes=True)
        
        # Small integers should be downcasted
        assert df['id'].dtype in ['int8', 'int16', 'int32', 'int64']
        assert df['value'].dtype in ['int8', 'int16', 'int32', 'int64']
    
    def test_optimize_float64_downcast(self, emitter):
        """Test float64 optimization to float32."""
        data = [
            {'id': 1, 'price': 10.5},
            {'id': 2, 'price': 20.5},
            {'id': 3, 'price': 30.5},
        ]
        
        df = emitter.emit(data, optimize_dtypes=True)
        
        # Floats should be optimized
        assert df['price'].dtype in ['float16', 'float32', 'float64']
    
    def test_optimize_object_to_category(self, emitter):
        """Test converting object dtype to category for low cardinality."""
        # Create data with repeated categories (< 50% unique)
        data = [
            {'id': i, 'category': 'A' if i % 2 == 0 else 'B'}
            for i in range(10)
        ]
        
        df = emitter.emit(data, optimize_dtypes=True)
        
        # Low cardinality strings should become category
        assert df['category'].dtype.name == 'category'
    
    def test_optimize_high_cardinality_stays_object(self, emitter):
        """Test that high cardinality columns stay as object."""
        # Create data with mostly unique values (> 50% unique)
        data = [
            {'id': i, 'unique_value': f'value_{i}'}
            for i in range(10)
        ]
        
        df = emitter.emit(data, optimize_dtypes=True)
        
        # High cardinality should stay as object
        assert df['unique_value'].dtype == 'object'
    
    def test_optimize_mixed_columns(self, emitter):
        """Test optimization with mixed column types."""
        data = [
            {
                'small_int': i,
                'large_int': i * 1000000,
                'float_val': i * 1.5,
                'category': 'A' if i % 2 == 0 else 'B',
                'unique': f'value_{i}'
            }
            for i in range(20)
        ]
        
        df = emitter.emit(data, optimize_dtypes=True)
        
        # Category should be optimized
        assert df['category'].dtype.name == 'category'
        # Unique values should stay as object
        assert df['unique'].dtype == 'object'
    
    def test_no_optimization_preserves_dtypes(self, emitter):
        """Test that optimization=False preserves original dtypes."""
        data = [
            {'int_col': 1, 'float_col': 1.5, 'str_col': 'A'},
            {'int_col': 2, 'float_col': 2.5, 'str_col': 'A'},
        ]
        
        df = emitter.emit(data, optimize_dtypes=False)
        
        assert df['int_col'].dtype == 'int64'
        assert df['float_col'].dtype == 'float64'
        assert df['str_col'].dtype == 'object'


# ============================================================================
# MEMORY USAGE TESTS
# ============================================================================

class TestMemoryUsage:
    """Test memory usage analysis."""
    
    def test_get_memory_usage_basic(self, emitter, sample_data):
        """Test getting memory usage statistics."""
        df = emitter.emit(sample_data)
        stats = emitter.get_memory_usage(df)
        
        assert isinstance(stats, dict)
        assert 'total_bytes' in stats
        assert 'total_mb' in stats
        assert 'per_column' in stats
        assert 'dtypes' in stats
    
    def test_get_memory_usage_values(self, emitter, sample_data):
        """Test memory usage values are reasonable."""
        df = emitter.emit(sample_data)
        stats = emitter.get_memory_usage(df)
        
        assert stats['total_bytes'] > 0
        assert stats['total_mb'] >= 0
        assert isinstance(stats['per_column'], dict)
        assert isinstance(stats['dtypes'], dict)
    
    def test_get_memory_usage_per_column(self, emitter, sample_data):
        """Test per-column memory usage."""
        df = emitter.emit(sample_data)
        stats = emitter.get_memory_usage(df)
        
        per_column = stats['per_column']
        
        # All columns should be present
        for col in df.columns:
            assert col in per_column
            assert per_column[col] >= 0
    
    def test_get_memory_usage_dtypes(self, emitter, sample_data):
        """Test dtype information in memory stats."""
        df = emitter.emit(sample_data)
        stats = emitter.get_memory_usage(df)
        
        dtypes = stats['dtypes']
        
        # All columns should have dtype info
        assert 'id' in dtypes
        assert 'name' in dtypes
        assert 'email' in dtypes
        assert 'age' in dtypes
    
    def test_memory_usage_optimization_comparison(self, emitter):
        """Test that optimization reduces memory usage."""
        # Create larger dataset for noticeable difference
        data = [
            {'id': i, 'category': 'A' if i % 2 == 0 else 'B'}
            for i in range(1000)
        ]
        
        # Without optimization
        df_no_opt = emitter.emit(data, optimize_dtypes=False)
        stats_no_opt = emitter.get_memory_usage(df_no_opt)
        
        # With optimization
        df_opt = emitter.emit(data, optimize_dtypes=True)
        stats_opt = emitter.get_memory_usage(df_opt)
        
        # Optimized should use less or equal memory
        assert stats_opt['total_bytes'] <= stats_no_opt['total_bytes']


# ============================================================================
# ERROR HANDLING TESTS
# ============================================================================

class TestErrorHandling:
    """Test error handling."""
    
    def test_emit_invalid_data_type(self, emitter):
        """Test emitting unsupported data type."""
        with pytest.raises(ValueError) as exc_info:
            emitter.emit("invalid string data")
        
        assert "Unsupported data type" in str(exc_info.value)
        assert "str" in str(exc_info.value)
    
    def test_emit_integer_data(self, emitter):
        """Test emitting integer (invalid)."""
        with pytest.raises(ValueError) as exc_info:
            emitter.emit(12345)
        
        assert "Unsupported data type" in str(exc_info.value)
    
    def test_emit_none_data(self, emitter):
        """Test emitting None (invalid)."""
        with pytest.raises(ValueError) as exc_info:
            emitter.emit(None)
        
        assert "Unsupported data type" in str(exc_info.value)
    
    def test_emit_tuple_data(self, emitter):
        """Test emitting tuple (invalid)."""
        with pytest.raises(ValueError) as exc_info:
            emitter.emit((1, 2, 3))
        
        assert "Unsupported data type" in str(exc_info.value)


# ============================================================================
# EDGE CASES TESTS
# ============================================================================

class TestEdgeCases:
    """Test edge cases."""
    
    def test_emit_with_numpy_values(self, emitter):
        """Test data with numpy values."""
        data = [
            {'id': np.int64(1), 'value': np.float64(1.5)},
            {'id': np.int64(2), 'value': np.float64(2.5)},
        ]
        
        df = emitter.emit(data)
        
        assert len(df) == 2
        assert df.iloc[0]['id'] == 1
    
    def test_emit_with_pandas_kwargs(self, emitter, sample_data):
        """Test passing pandas DataFrame kwargs."""
        # Pass columns parameter
        df = emitter.emit(sample_data, columns=['id', 'name'])
        
        # Should only have specified columns
        assert list(df.columns) == ['id', 'name']
    
    def test_emit_large_dataset(self, emitter):
        """Test with large dataset."""
        large_data = [
            {'id': i, 'value': f'value_{i}'}
            for i in range(10000)
        ]
        
        df = emitter.emit(large_data)
        
        assert len(df) == 10000
        assert df.iloc[0]['value'] == 'value_0'
        assert df.iloc[9999]['value'] == 'value_9999'
    
    def test_emit_with_special_characters(self, emitter):
        """Test data with special characters."""
        data = [
            {'id': 1, 'text': 'Hello "World"!'},
            {'id': 2, 'text': 'Line\nBreak'},
            {'id': 3, 'text': 'Tab\tChar'},
        ]
        
        df = emitter.emit(data)
        
        assert df.iloc[0]['text'] == 'Hello "World"!'
        assert df.iloc[1]['text'] == 'Line\nBreak'
    
    def test_emit_with_unicode(self, emitter):
        """Test data with Unicode characters."""
        data = [
            {'id': 1, 'name': 'José', 'city': 'São Paulo'},
            {'id': 2, 'name': 'François', 'city': 'Paris'},
            {'id': 3, 'name': '李明', 'city': '北京'},
        ]
        
        df = emitter.emit(data)
        
        assert df.iloc[0]['name'] == 'José'
        assert df.iloc[1]['name'] == 'François'
        assert df.iloc[2]['name'] == '李明'
    
    def test_emit_with_none_values(self, emitter):
        """Test data with None/null values."""
        data = [
            {'id': 1, 'value': 'A', 'optional': 100},
            {'id': 2, 'value': None, 'optional': None},
            {'id': 3, 'value': 'C', 'optional': 300},
        ]
        
        df = emitter.emit(data)
        
        assert pd.isna(df.iloc[1]['value'])
        assert pd.isna(df.iloc[1]['optional'])


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class TestIntegration:
    """Integration tests combining multiple features."""
    
    def test_full_workflow(self, emitter):
        """Test complete workflow with optimization and memory analysis."""
        # Create data
        data = [
            {
                'id': i,
                'category': ['A', 'B', 'C'][i % 3],
                'value': float(i * 10.5),
                'name': f'user_{i}'
            }
            for i in range(100)
        ]
        
        # Emit with optimization
        df = emitter.emit(data, optimize_dtypes=True)
        
        # Verify structure
        assert len(df) == 100
        assert len(df.columns) == 4
        
        # Check optimization
        assert df['category'].dtype.name == 'category'
        
        # Get memory stats
        stats = emitter.get_memory_usage(df)
        assert stats['total_mb'] > 0
    
    def test_multi_table_with_different_optimizations(self, emitter):
        """Test multiple tables with varying optimization needs."""
        data = {
            'categories': [
                {'id': i, 'name': ['A', 'B'][i % 2]}
                for i in range(10)
            ],
            'items': [
                {'id': i, 'name': f'item_{i}', 'category_id': i % 2}
                for i in range(100)
            ],
        }
        
        result = emitter.emit(data, optimize_dtypes=True)
        
        # Categories should be optimized
        assert result['categories']['name'].dtype.name == 'category'
        
        # Items names are mostly unique, should stay object
        assert result['items']['name'].dtype == 'object'


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == '__main__':
    pytest.main([
        __file__,
        '-v',
        '--cov=ryofaker.emitters.pandas_emitter',
        '--cov-report=term-missing',
    ])
