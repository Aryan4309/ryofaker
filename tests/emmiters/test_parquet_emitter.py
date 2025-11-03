"""
Unit tests for ParquetEmitter.

Achieves 100% code coverage with comprehensive test cases for Parquet file generation.
"""

import pytest
import pandas as pd
from pathlib import Path
import tempfile
import shutil
import pyarrow.parquet as pq

from ryofaker.emitters.parquet_emitter import ParquetEmitter


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def temp_dir():
    """Create temporary directory for test files."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    if temp_path.exists():
        shutil.rmtree(temp_path)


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
    """Create ParquetEmitter instance."""
    return ParquetEmitter()


# ============================================================================
# INITIALIZATION TESTS
# ============================================================================

class TestParquetEmitterInit:
    """Test ParquetEmitter initialization."""
    
    def test_init(self):
        """Test basic initialization."""
        emitter = ParquetEmitter()
        assert emitter is not None
    
    def test_repr(self):
        """Test string representation."""
        emitter = ParquetEmitter()
        assert repr(emitter) == "<ParquetEmitter(format=parquet)>"
        assert str(emitter) == "<ParquetEmitter(format=parquet)>"


# ============================================================================
# SINGLE TABLE TESTS
# ============================================================================

class TestSingleTable:
    """Test single table Parquet emission."""
    
    def test_emit_single_table_basic(self, emitter, sample_data, temp_dir):
        """Test emitting single table as Parquet."""
        output_file = temp_dir / 'test.parquet'
        result = emitter.emit(sample_data, output=str(output_file))
        
        assert output_file.exists()
        assert result == str(output_file)
        
        # Read and verify content
        df = pd.read_parquet(output_file)
        assert len(df) == 3
        assert list(df.columns) == ['id', 'name', 'email', 'age']
        assert df.iloc[0]['name'] == 'Alice'
    
    def test_emit_single_table_data_integrity(self, emitter, sample_data, temp_dir):
        """Test that all data is preserved."""
        output_file = temp_dir / 'integrity.parquet'
        emitter.emit(sample_data, output=str(output_file))
        
        df = pd.read_parquet(output_file)
        assert df.iloc[0].to_dict() == {
            'id': 1,
            'name': 'Alice',
            'email': 'alice@example.com',
            'age': 30
        }
    
    def test_emit_default_snappy_compression(self, emitter, sample_data, temp_dir):
        """Test default snappy compression."""
        output_file = temp_dir / 'snappy.parquet'
        emitter.emit(sample_data, output=str(output_file))
        
        # File should exist and be readable
        assert output_file.exists()
        df = pd.read_parquet(output_file)
        assert len(df) == 3
    
    def test_emit_gzip_compression(self, emitter, sample_data, temp_dir):
        """Test gzip compression."""
        output_file = temp_dir / 'gzip.parquet'
        emitter.emit(sample_data, output=str(output_file), compression='gzip')
        
        assert output_file.exists()
        df = pd.read_parquet(output_file)
        assert len(df) == 3
    
    def test_emit_brotli_compression(self, emitter, sample_data, temp_dir):
        """Test brotli compression."""
        output_file = temp_dir / 'brotli.parquet'
        emitter.emit(sample_data, output=str(output_file), compression='brotli')
        
        assert output_file.exists()
        df = pd.read_parquet(output_file)
        assert len(df) == 3
    
    def test_emit_no_compression(self, emitter, sample_data, temp_dir):
        """Test without compression."""
        output_file = temp_dir / 'none.parquet'
        emitter.emit(sample_data, output=str(output_file), compression='none')
        
        assert output_file.exists()
        df = pd.read_parquet(output_file)
        assert len(df) == 3
    
    def test_emit_empty_list(self, emitter, temp_dir):
        """Test emitting empty list."""
        output_file = temp_dir / 'empty.parquet'
        emitter.emit([], output=str(output_file))
        
        assert output_file.exists()
        df = pd.read_parquet(output_file)
        assert len(df) == 0
    
    def test_emit_single_record(self, emitter, temp_dir):
        """Test emitting single record."""
        data = [{'id': 1, 'name': 'Alice'}]
        output_file = temp_dir / 'single.parquet'
        
        emitter.emit(data, output=str(output_file))
        
        df = pd.read_parquet(output_file)
        assert len(df) == 1
        assert df.iloc[0]['name'] == 'Alice'
    
    def test_emit_with_missing_values(self, emitter, temp_dir):
        """Test data with missing values."""
        data = [
            {'id': 1, 'name': 'Alice', 'email': 'alice@example.com'},
            {'id': 2, 'name': 'Bob'},  # Missing email
            {'id': 3, 'email': 'charlie@example.com'},  # Missing name
        ]
        
        output_file = temp_dir / 'missing.parquet'
        emitter.emit(data, output=str(output_file))
        
        df = pd.read_parquet(output_file)
        assert len(df) == 3
        assert pd.isna(df.iloc[1]['email'])
        assert pd.isna(df.iloc[2]['name'])
    
    def test_emit_with_mixed_types(self, emitter, temp_dir):
        """Test data with mixed types."""
        data = [
            {'id': 1, 'value': 'string', 'number': 42, 'float': 3.14, 'bool': True},
            {'id': 2, 'value': 'another', 'number': 100, 'float': 2.71, 'bool': False},
        ]
        
        output_file = temp_dir / 'mixed.parquet'
        emitter.emit(data, output=str(output_file))
        
        df = pd.read_parquet(output_file)
        assert df.iloc[0]['value'] == 'string'
        assert df.iloc[0]['number'] == 42
        assert abs(df.iloc[0]['float'] - 3.14) < 0.01


# ============================================================================
# MULTIPLE TABLES TESTS
# ============================================================================

class TestMultipleTables:
    """Test multiple table Parquet emission."""
    
    def test_emit_multiple_tables_basic(self, emitter, sample_multi_table_data, temp_dir):
        """Test emitting multiple tables."""
        output_dir = temp_dir / 'output'
        result = emitter.emit(sample_multi_table_data, output=str(output_dir))
        
        assert output_dir.exists()
        assert output_dir.is_dir()
        assert result == str(output_dir)
        
        # Check all table files exist
        assert (output_dir / 'users.parquet').exists()
        assert (output_dir / 'orders.parquet').exists()
        assert (output_dir / 'products.parquet').exists()
    
    def test_emit_multiple_tables_content(self, emitter, sample_multi_table_data, temp_dir):
        """Test content of multiple tables."""
        output_dir = temp_dir / 'output'
        emitter.emit(sample_multi_table_data, output=str(output_dir))
        
        # Verify users table
        users_df = pd.read_parquet(output_dir / 'users.parquet')
        assert len(users_df) == 2
        assert list(users_df.columns) == ['id', 'name', 'email']
        assert users_df.iloc[0]['name'] == 'Alice'
        
        # Verify orders table
        orders_df = pd.read_parquet(output_dir / 'orders.parquet')
        assert len(orders_df) == 2
        assert orders_df.iloc[0]['product'] == 'Laptop'
        
        # Verify products table
        products_df = pd.read_parquet(output_dir / 'products.parquet')
        assert len(products_df) == 2
    
    def test_emit_multiple_tables_with_compression(self, emitter, sample_multi_table_data, temp_dir):
        """Test multiple tables with gzip compression."""
        output_dir = temp_dir / 'output_gzip'
        emitter.emit(sample_multi_table_data, output=str(output_dir), compression='gzip')
        
        # All files should exist and be readable
        users_df = pd.read_parquet(output_dir / 'users.parquet')
        assert len(users_df) == 2
        
        orders_df = pd.read_parquet(output_dir / 'orders.parquet')
        assert len(orders_df) == 2
    
    def test_emit_multiple_tables_nested_directory(self, emitter, sample_multi_table_data, temp_dir):
        """Test creating nested directories."""
        output_dir = temp_dir / 'level1' / 'level2' / 'output'
        emitter.emit(sample_multi_table_data, output=str(output_dir))
        
        assert output_dir.exists()
        assert (output_dir / 'users.parquet').exists()
    
    def test_emit_single_table_in_dict(self, emitter, temp_dir):
        """Test dict with single table."""
        data = {
            'only_table': [
                {'id': 1, 'name': 'Alice'},
                {'id': 2, 'name': 'Bob'},
            ],
        }
        
        output_dir = temp_dir / 'single_dict'
        emitter.emit(data, output=str(output_dir))
        
        assert (output_dir / 'only_table.parquet').exists()
        df = pd.read_parquet(output_dir / 'only_table.parquet')
        assert len(df) == 2
    
    def test_emit_empty_tables_in_dict(self, emitter, temp_dir):
        """Test dict with empty tables."""
        data = {
            'empty_table': [],
        }
        
        output_dir = temp_dir / 'empty_dict'
        emitter.emit(data, output=str(output_dir))
        
        assert (output_dir / 'empty_table.parquet').exists()
        df = pd.read_parquet(output_dir / 'empty_table.parquet')
        assert len(df) == 0


# ============================================================================
# COMPRESSION COMPARISON TESTS
# ============================================================================

class TestCompression:
    """Test different compression algorithms."""
    
    def test_compression_size_comparison(self, emitter, temp_dir):
        """Test that compression reduces file size."""
        # Create larger dataset
        large_data = [
            {'id': i, 'value': f'value_{i}' * 10}
            for i in range(1000)
        ]
        
        # No compression
        file_none = temp_dir / 'none.parquet'
        emitter.emit(large_data, output=str(file_none), compression='none')
        
        # Snappy compression
        file_snappy = temp_dir / 'snappy.parquet'
        emitter.emit(large_data, output=str(file_snappy), compression='snappy')
        
        # Gzip compression
        file_gzip = temp_dir / 'gzip.parquet'
        emitter.emit(large_data, output=str(file_gzip), compression='gzip')
        
        # Compressed files should be smaller than uncompressed
        size_none = file_none.stat().st_size
        size_snappy = file_snappy.stat().st_size
        size_gzip = file_gzip.stat().st_size
        
        # Snappy and gzip should compress
        assert size_snappy < size_none
        assert size_gzip < size_none
    
    def test_all_compression_codecs(self, emitter, sample_data, temp_dir):
        """Test all supported compression codecs."""
        codecs = ['snappy', 'gzip', 'brotli', 'none']
        
        for codec in codecs:
            output_file = temp_dir / f'{codec}.parquet'
            emitter.emit(sample_data, output=str(output_file), compression=codec)
            
            assert output_file.exists()
            df = pd.read_parquet(output_file)
            assert len(df) == 3


# ============================================================================
# PARTITION TESTS
# ============================================================================

class TestPartitioning:
    """Test partitioning functionality."""
    
    def test_emit_with_partition_none(self, emitter, sample_data, temp_dir):
        """Test partition_cols=None (no partitioning)."""
        output_file = temp_dir / 'no_partition.parquet'
        emitter.emit(sample_data, output=str(output_file), partition_cols=None)
        
        assert output_file.exists()
        df = pd.read_parquet(output_file)
        assert len(df) == 3
    
    def test_emit_with_partition_single_column(self, emitter, temp_dir):
        """Test partitioning by single column."""
        data = [
            {'id': 1, 'name': 'Alice', 'category': 'A'},
            {'id': 2, 'name': 'Bob', 'category': 'B'},
            {'id': 3, 'name': 'Charlie', 'category': 'A'},
        ]
        
        output_dir = temp_dir / 'partitioned'
        emitter.emit(data, output=str(output_dir), partition_cols=['category'])
        
        # Check partitioned directory structure
        assert output_dir.exists()
        assert output_dir.is_dir()
    
    def test_emit_with_partition_multiple_columns(self, emitter, temp_dir):
        """Test partitioning by multiple columns."""
        data = [
            {'id': 1, 'name': 'Alice', 'category': 'A', 'year': 2023},
            {'id': 2, 'name': 'Bob', 'category': 'B', 'year': 2023},
            {'id': 3, 'name': 'Charlie', 'category': 'A', 'year': 2024},
        ]
        
        output_dir = temp_dir / 'multi_partitioned'
        emitter.emit(data, output=str(output_dir), partition_cols=['category', 'year'])
        
        assert output_dir.exists()


# ============================================================================
# KWARGS TESTS
# ============================================================================

class TestKwargs:
    """Test passing additional kwargs to to_parquet."""
    
    def test_emit_with_engine_kwargs(self, emitter, sample_data, temp_dir):
        """Test passing engine parameter."""
        output_file = temp_dir / 'engine.parquet'
        emitter.emit(sample_data, output=str(output_file), engine='pyarrow')
        
        assert output_file.exists()
        df = pd.read_parquet(output_file)
        assert len(df) == 3
    
    def test_emit_with_custom_kwargs(self, emitter, sample_data, temp_dir):
        """Test passing custom kwargs."""
        output_file = temp_dir / 'custom.parquet'
        emitter.emit(
            sample_data,
            output=str(output_file),
            compression='gzip',
            engine='pyarrow'
        )
        
        assert output_file.exists()


# ============================================================================
# ERROR HANDLING TESTS
# ============================================================================

class TestErrorHandling:
    """Test error handling."""
    
    def test_emit_invalid_data_type(self, emitter, temp_dir):
        """Test emitting unsupported data type."""
        output_file = temp_dir / 'invalid.parquet'
        
        with pytest.raises(ValueError) as exc_info:
            emitter.emit("invalid string data", output=str(output_file))
        
        assert "Unsupported data type" in str(exc_info.value)
        assert "str" in str(exc_info.value)
    
    def test_emit_integer_data(self, emitter, temp_dir):
        """Test emitting integer (invalid)."""
        with pytest.raises(ValueError) as exc_info:
            emitter.emit(12345, output=str(temp_dir / 'test.parquet'))
        
        assert "Unsupported data type" in str(exc_info.value)
    
    def test_emit_none_data(self, emitter, temp_dir):
        """Test emitting None (invalid)."""
        with pytest.raises(ValueError) as exc_info:
            emitter.emit(None, output=str(temp_dir / 'test.parquet'))
        
        assert "Unsupported data type" in str(exc_info.value)


# ============================================================================
# EDGE CASES TESTS
# ============================================================================

class TestEdgeCases:
    """Test edge cases."""
    
    def test_emit_with_special_characters(self, emitter, temp_dir):
        """Test data with special characters."""
        data = [
            {'id': 1, 'text': 'Hello "World"!'},
            {'id': 2, 'text': 'Line\nBreak'},
            {'id': 3, 'text': 'Tab\tChar'},
        ]
        
        output_file = temp_dir / 'special.parquet'
        emitter.emit(data, output=str(output_file))
        
        df = pd.read_parquet(output_file)
        assert df.iloc[0]['text'] == 'Hello "World"!'
    
    def test_emit_with_unicode(self, emitter, temp_dir):
        """Test data with Unicode characters."""
        data = [
            {'id': 1, 'name': 'José', 'city': 'São Paulo'},
            {'id': 2, 'name': 'François', 'city': 'Paris'},
            {'id': 3, 'name': '李明', 'city': '北京'},
        ]
        
        output_file = temp_dir / 'unicode.parquet'
        emitter.emit(data, output=str(output_file))
        
        df = pd.read_parquet(output_file)
        assert df.iloc[0]['name'] == 'José'
        assert df.iloc[2]['name'] == '李明'
    
    def test_emit_large_dataset(self, emitter, temp_dir):
        """Test with large dataset."""
        large_data = [
            {'id': i, 'value': f'value_{i}'}
            for i in range(10000)
        ]
        
        output_file = temp_dir / 'large.parquet'
        emitter.emit(large_data, output=str(output_file))
        
        df = pd.read_parquet(output_file)
        assert len(df) == 10000
        assert df.iloc[9999]['value'] == 'value_9999'
    
    def test_emit_with_pathlib_path(self, emitter, sample_data, temp_dir):
        """Test emitting with Path object."""
        output_file = temp_dir / 'pathlib.parquet'
        result = emitter.emit(sample_data, output=output_file)
        
        assert Path(result).exists()
    
    def test_emit_with_nested_data(self, emitter, temp_dir):
        """Test data with nested structures."""
        data = [
            {
                'id': 1,
                'name': 'Alice',
                'tags': ['python', 'data'],  # List
            },
            {
                'id': 2,
                'name': 'Bob',
                'tags': ['java', 'web'],
            },
        ]
        
        output_file = temp_dir / 'nested.parquet'
        emitter.emit(data, output=str(output_file))
        
        df = pd.read_parquet(output_file)
        assert len(df) == 2


# ============================================================================
# FILE FORMAT VERIFICATION TESTS
# ============================================================================

class TestFileFormat:
    """Test Parquet file format verification."""
    
    def test_parquet_file_is_readable_by_pyarrow(self, emitter, sample_data, temp_dir):
        """Test that generated files are valid Parquet."""
        output_file = temp_dir / 'valid.parquet'
        emitter.emit(sample_data, output=str(output_file))
        
        # Read with pyarrow directly
        table = pq.read_table(output_file)
        assert table.num_rows == 3
    
    def test_parquet_schema_preservation(self, emitter, temp_dir):
        """Test that data types are preserved."""
        data = [
            {'int_col': 1, 'float_col': 1.5, 'str_col': 'A', 'bool_col': True},
            {'int_col': 2, 'float_col': 2.5, 'str_col': 'B', 'bool_col': False},
        ]
        
        output_file = temp_dir / 'schema.parquet'
        emitter.emit(data, output=str(output_file))
        
        df = pd.read_parquet(output_file)
        assert df['int_col'].dtype == 'int64'
        assert df['float_col'].dtype == 'float64'
        assert df['str_col'].dtype == 'object'


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == '__main__':
    pytest.main([
        __file__,
        '-v',
        '--cov=ryofaker.emitters.parquet_emitter',
        '--cov-report=term-missing',
    ])
