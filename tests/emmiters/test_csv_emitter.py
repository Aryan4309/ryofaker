"""
Unit tests for CSVEmitter - CORRECTED VERSION.

Fixed: Empty data tests now handle pandas EmptyDataError properly.
"""

import pytest
import pandas as pd
from pathlib import Path
import tempfile
import shutil
import csv

from ryofaker.emitters.csv_emitter import CSVEmitter


# ============================================================================
# FIXTURES (unchanged)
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
            {'id': 103, 'user_id': 1, 'product': 'Keyboard', 'amount': 75.00},
        ],
        'products': [
            {'id': 1, 'name': 'Laptop', 'price': 1200.50},
            {'id': 2, 'name': 'Mouse', 'price': 25.99},
        ],
    }


@pytest.fixture
def emitter():
    """Create CSVEmitter instance."""
    return CSVEmitter()


# ============================================================================
# INITIALIZATION TESTS
# ============================================================================

class TestCSVEmitterInit:
    """Test CSVEmitter initialization."""
    
    def test_init(self):
        """Test basic initialization."""
        emitter = CSVEmitter()
        assert emitter is not None
    
    def test_repr(self):
        """Test string representation."""
        emitter = CSVEmitter()
        assert repr(emitter) == "<CSVEmitter(format=csv)>"
        assert str(emitter) == "<CSVEmitter(format=csv)>"


# ============================================================================
# SINGLE TABLE TESTS
# ============================================================================

class TestSingleTable:
    """Test single table CSV emission."""
    
    def test_emit_single_table_basic(self, emitter, sample_data, temp_dir):
        """Test emitting single table with default settings."""
        output_file = temp_dir / 'test.csv'
        result = emitter.emit(sample_data, output=str(output_file))
        
        assert output_file.exists()
        assert result == str(output_file)
        
        df = pd.read_csv(output_file)
        assert len(df) == 3
        assert list(df.columns) == ['id', 'name', 'email', 'age']
        assert df.iloc[0]['name'] == 'Alice'
    
    def test_emit_single_table_data_integrity(self, emitter, sample_data, temp_dir):
        """Test that data is preserved correctly."""
        output_file = temp_dir / 'integrity.csv'
        emitter.emit(sample_data, output=str(output_file))
        
        df = pd.read_csv(output_file)
        assert df.iloc[0].to_dict() == {'id': 1, 'name': 'Alice', 'email': 'alice@example.com', 'age': 30}
    
    def test_emit_with_tab_separator(self, emitter, sample_data, temp_dir):
        """Test TSV format with tab separator."""
        output_file = temp_dir / 'test.tsv'
        result = emitter.emit(sample_data, output=str(output_file), sep='\t')
        
        assert output_file.exists()
        df = pd.read_csv(output_file, sep='\t')
        assert len(df) == 3
        
        with open(output_file, 'r') as f:
            first_line = f.readline()
            assert '\t' in first_line
    
    def test_emit_with_pipe_separator(self, emitter, sample_data, temp_dir):
        """Test pipe-delimited format."""
        output_file = temp_dir / 'test.psv'
        emitter.emit(sample_data, output=str(output_file), sep='|')
        
        df = pd.read_csv(output_file, sep='|')
        assert len(df) == 3
    
    def test_emit_with_utf8_encoding(self, emitter, temp_dir):
        """Test UTF-8 encoding with special characters."""
        data = [
            {'id': 1, 'name': 'José', 'city': 'São Paulo'},
            {'id': 2, 'name': 'François', 'city': 'Paris'},
            {'id': 3, 'name': '李明', 'city': '北京'},
        ]
        
        output_file = temp_dir / 'utf8.csv'
        emitter.emit(data, output=str(output_file), encoding='utf-8')
        
        df = pd.read_csv(output_file, encoding='utf-8')
        assert df.iloc[0]['name'] == 'José'
        assert df.iloc[2]['name'] == '李明'
    
    def test_emit_with_latin1_encoding(self, emitter, temp_dir):
        """Test latin-1 encoding."""
        data = [{'id': 1, 'name': 'José', 'city': 'São Paulo'}]
        
        output_file = temp_dir / 'latin1.csv'
        emitter.emit(data, output=str(output_file), encoding='latin-1')
        
        df = pd.read_csv(output_file, encoding='latin-1')
        assert df.iloc[0]['name'] == 'José'
    
    def test_emit_with_kwargs_header(self, emitter, sample_data, temp_dir):
        """Test passing additional kwargs (header=False)."""
        output_file = temp_dir / 'no_header.csv'
        emitter.emit(sample_data, output=str(output_file), header=False)
        
        df = pd.read_csv(output_file, header=None)
        assert len(df) == 3
        assert df.iloc[0][1] == 'Alice'
    
    def test_emit_with_kwargs_quoting(self, emitter, sample_data, temp_dir):
        """Test quoting parameter."""
        output_file = temp_dir / 'quoted.csv'
        emitter.emit(sample_data, output=str(output_file), quoting=csv.QUOTE_ALL)
        
        with open(output_file, 'r') as f:
            first_data_line = f.readlines()[1]
            assert first_data_line.startswith('"')
    
    # ========================================================================
    # FIXED: Empty list test
    # ========================================================================
    def test_emit_empty_list(self, emitter, temp_dir):
        """Test emitting empty data list."""
        output_file = temp_dir / 'empty.csv'
        emitter.emit([], output=str(output_file))
        
        # File should exist
        assert output_file.exists()
        
        # Read file content manually (pandas can't read empty CSVs)
        with open(output_file, 'r') as f:
            content = f.read()
        
        # Should only have newline or be empty
        assert len(content.strip()) == 0
    
    def test_emit_single_row(self, emitter, temp_dir):
        """Test emitting single row."""
        data = [{'id': 1, 'name': 'Alice'}]
        output_file = temp_dir / 'single.csv'
        
        emitter.emit(data, output=str(output_file))
        
        df = pd.read_csv(output_file)
        assert len(df) == 1
        assert df.iloc[0]['name'] == 'Alice'


# ============================================================================
# MULTIPLE TABLES TESTS
# ============================================================================

class TestMultipleTables:
    """Test multiple table CSV emission."""
    
    def test_emit_multiple_tables_basic(self, emitter, sample_multi_table_data, temp_dir):
        """Test emitting multiple tables to directory."""
        output_dir = temp_dir / 'output'
        result = emitter.emit(sample_multi_table_data, output=str(output_dir))
        
        assert output_dir.exists()
        assert output_dir.is_dir()
        assert result == str(output_dir)
        
        assert (output_dir / 'users.csv').exists()
        assert (output_dir / 'orders.csv').exists()
        assert (output_dir / 'products.csv').exists()
    
    def test_emit_multiple_tables_content(self, emitter, sample_multi_table_data, temp_dir):
        """Test content of multiple tables."""
        output_dir = temp_dir / 'output'
        emitter.emit(sample_multi_table_data, output=str(output_dir))
        
        users_df = pd.read_csv(output_dir / 'users.csv')
        assert len(users_df) == 2
        assert list(users_df.columns) == ['id', 'name', 'email']
        
        orders_df = pd.read_csv(output_dir / 'orders.csv')
        assert len(orders_df) == 3
        
        products_df = pd.read_csv(output_dir / 'products.csv')
        assert len(products_df) == 2
    
    def test_emit_multiple_tables_with_separator(self, emitter, sample_multi_table_data, temp_dir):
        """Test multiple tables with custom separator."""
        output_dir = temp_dir / 'output_tsv'
        emitter.emit(sample_multi_table_data, output=str(output_dir), sep='\t')
        
        users_df = pd.read_csv(output_dir / 'users.csv', sep='\t')
        assert len(users_df) == 2
    
    def test_emit_multiple_tables_with_encoding(self, emitter, temp_dir):
        """Test multiple tables with different encoding."""
        data = {
            'international': [
                {'id': 1, 'name': 'José'},
                {'id': 2, 'name': '李明'},
            ],
        }
        
        output_dir = temp_dir / 'output_utf8'
        emitter.emit(data, output=str(output_dir), encoding='utf-8')
        
        df = pd.read_csv(output_dir / 'international.csv', encoding='utf-8')
        assert df.iloc[0]['name'] == 'José'
    
    def test_emit_multiple_tables_directory_exists(self, emitter, sample_multi_table_data, temp_dir):
        """Test emitting to existing directory."""
        output_dir = temp_dir / 'existing'
        output_dir.mkdir()
        
        emitter.emit(sample_multi_table_data, output=str(output_dir))
        assert (output_dir / 'users.csv').exists()
    
    def test_emit_multiple_tables_nested_directory(self, emitter, sample_multi_table_data, temp_dir):
        """Test creating nested directories."""
        output_dir = temp_dir / 'level1' / 'level2' / 'output'
        emitter.emit(sample_multi_table_data, output=str(output_dir))
        
        assert output_dir.exists()
        assert (output_dir / 'users.csv').exists()
    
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
        
        assert (output_dir / 'only_table.csv').exists()
        df = pd.read_csv(output_dir / 'only_table.csv')
        assert len(df) == 2
    
    # ========================================================================
    # FIXED: Empty tables in dict test
    # ========================================================================
    def test_emit_empty_tables_in_dict(self, emitter, temp_dir):
        """Test dict with empty tables."""
        data = {
            'empty_table': [],
        }
        
        output_dir = temp_dir / 'empty_dict'
        emitter.emit(data, output=str(output_dir))
        
        # File should exist
        assert (output_dir / 'empty_table.csv').exists()
        
        # Read file content manually
        with open(output_dir / 'empty_table.csv', 'r') as f:
            content = f.read()
        
        # Should only have newline or be empty
        assert len(content.strip()) == 0


# ============================================================================
# ERROR HANDLING TESTS
# ============================================================================

class TestErrorHandling:
    """Test error handling."""
    
    def test_emit_invalid_data_type(self, emitter, temp_dir):
        """Test emitting unsupported data type."""
        output_file = temp_dir / 'invalid.csv'
        
        with pytest.raises(ValueError) as exc_info:
            emitter.emit("invalid string data", output=str(output_file))
        
        assert "Unsupported data type" in str(exc_info.value)
        assert "str" in str(exc_info.value)
    
    def test_emit_integer_data(self, emitter, temp_dir):
        """Test emitting integer (invalid)."""
        with pytest.raises(ValueError) as exc_info:
            emitter.emit(12345, output=str(temp_dir / 'test.csv'))
        
        assert "Unsupported data type" in str(exc_info.value)
    
    def test_emit_none_data(self, emitter, temp_dir):
        """Test emitting None (invalid)."""
        with pytest.raises(ValueError) as exc_info:
            emitter.emit(None, output=str(temp_dir / 'test.csv'))
        
        assert "Unsupported data type" in str(exc_info.value)


# ============================================================================
# EDGE CASES TESTS
# ============================================================================

class TestEdgeCases:
    """Test edge cases."""
    
    def test_emit_with_special_characters_in_data(self, emitter, temp_dir):
        """Test data with special characters."""
        data = [
            {'id': 1, 'text': 'Hello, "World"!'},
            {'id': 2, 'text': 'Line\nBreak'},
            {'id': 3, 'text': 'Tab\tCharacter'},
        ]
        
        output_file = temp_dir / 'special.csv'
        emitter.emit(data, output=str(output_file))
        
        df = pd.read_csv(output_file)
        assert df.iloc[0]['text'] == 'Hello, "World"!'
    
    def test_emit_with_mixed_types(self, emitter, temp_dir):
        """Test data with mixed data types."""
        data = [
            {'id': 1, 'value': 'string', 'number': 42, 'float': 3.14, 'bool': True},
            {'id': 2, 'value': 'another', 'number': 100, 'float': 2.71, 'bool': False},
        ]
        
        output_file = temp_dir / 'mixed.csv'
        emitter.emit(data, output=str(output_file))
        
        df = pd.read_csv(output_file)
        assert df.iloc[0]['value'] == 'string'
        assert df.iloc[0]['number'] == 42
    
    def test_emit_with_missing_values(self, emitter, temp_dir):
        """Test data with missing values."""
        data = [
            {'id': 1, 'name': 'Alice', 'email': 'alice@example.com'},
            {'id': 2, 'name': 'Bob'},
            {'id': 3, 'email': 'charlie@example.com'},
        ]
        
        output_file = temp_dir / 'missing.csv'
        emitter.emit(data, output=str(output_file))
        
        df = pd.read_csv(output_file)
        assert len(df) == 3
        assert pd.isna(df.iloc[1]['email'])
    
    def test_emit_large_dataset(self, emitter, temp_dir):
        """Test emitting large dataset."""
        large_data = [
            {'id': i, 'value': f'value_{i}'}
            for i in range(10000)
        ]
        
        output_file = temp_dir / 'large.csv'
        emitter.emit(large_data, output=str(output_file))
        
        df = pd.read_csv(output_file)
        assert len(df) == 10000
        assert df.iloc[9999]['value'] == 'value_9999'
    
    def test_emit_with_unicode_column_names(self, emitter, temp_dir):
        """Test data with unicode column names."""
        data = [
            {'编号': 1, '姓名': '张三'},
            {'编号': 2, '姓名': '李四'},
        ]
        
        output_file = temp_dir / 'unicode_cols.csv'
        emitter.emit(data, output=str(output_file), encoding='utf-8')
        
        df = pd.read_csv(output_file, encoding='utf-8')
        assert '编号' in df.columns
        assert df.iloc[0]['姓名'] == '张三'


# ============================================================================
# PATH HANDLING TESTS
# ============================================================================

class TestPathHandling:
    """Test path handling."""
    
    def test_emit_with_pathlib_path(self, emitter, sample_data, temp_dir):
        """Test emitting with Path object."""
        output_file = temp_dir / 'pathlib.csv'
        result = emitter.emit(sample_data, output=output_file)
        
        assert Path(result).exists()
        assert str(result) == str(output_file)
    
    def test_emit_creates_parent_directories(self, emitter, sample_data, temp_dir):
        """Test that parent directories are created for dict data."""
        output_dir = temp_dir / 'deep' / 'nested' / 'path'
        data = {'table': sample_data}
        
        emitter.emit(data, output=str(output_dir))
        
        assert output_dir.exists()
        assert (output_dir / 'table.csv').exists()


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == '__main__':
    pytest.main([
        __file__,
        '-v',
        '--cov=ryofaker.emitters.csv_emitter',
        '--cov-report=term-missing',
    ])
format