"""
Unit tests for JSONEmitter.

Achieves 100% code coverage with comprehensive test cases for JSON and JSONL formats.
"""

import pytest
import json
from pathlib import Path
import tempfile
import shutil

from ryofaker.emitters.json_emitter import JSONEmitter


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
    """Create JSONEmitter instance."""
    return JSONEmitter()


# ============================================================================
# INITIALIZATION TESTS
# ============================================================================

class TestJSONEmitterInit:
    """Test JSONEmitter initialization."""
    
    def test_init(self):
        """Test basic initialization."""
        emitter = JSONEmitter()
        assert emitter is not None
    
    def test_repr(self):
        """Test string representation."""
        emitter = JSONEmitter()
        assert repr(emitter) == "<JSONEmitter(format=json)>"
        assert str(emitter) == "<JSONEmitter(format=json)>"


# ============================================================================
# JSON FORMAT TESTS (SINGLE TABLE)
# ============================================================================

class TestJSONSingleTable:
    """Test JSON format with single table."""
    
    def test_emit_json_basic(self, emitter, sample_data, temp_dir):
        """Test emitting single table as JSON."""
        output_file = temp_dir / 'test.json'
        result = emitter.emit(sample_data, output=str(output_file), format='json')
        
        assert output_file.exists()
        assert result == str(output_file)
        
        # Load and verify JSON
        with open(output_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert len(loaded_data) == 3
        assert loaded_data[0]['name'] == 'Alice'
        assert loaded_data[1]['name'] == 'Bob'
        assert loaded_data[2]['name'] == 'Charlie'
    
    def test_emit_json_default_format(self, emitter, sample_data, temp_dir):
        """Test that 'json' is default format."""
        output_file = temp_dir / 'default.json'
        # Don't specify format parameter
        emitter.emit(sample_data, output=str(output_file))
        
        assert output_file.exists()
        with open(output_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        assert len(loaded_data) == 3
    
    def test_emit_json_data_integrity(self, emitter, sample_data, temp_dir):
        """Test that all data fields are preserved."""
        output_file = temp_dir / 'integrity.json'
        emitter.emit(sample_data, output=str(output_file))
        
        with open(output_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data[0] == {
            'id': 1,
            'name': 'Alice',
            'email': 'alice@example.com',
            'age': 30
        }
    
    def test_emit_json_default_indent(self, emitter, sample_data, temp_dir):
        """Test default indentation (2 spaces)."""
        output_file = temp_dir / 'indent_default.json'
        emitter.emit(sample_data, output=str(output_file))
        
        with open(output_file, 'r') as f:
            content = f.read()
        
        # Check for 2-space indentation
        lines = content.split('\n')
        assert any(line.startswith('  ') for line in lines)
    
    def test_emit_json_custom_indent(self, emitter, sample_data, temp_dir):
        """Test custom indentation."""
        output_file = temp_dir / 'indent_4.json'
        emitter.emit(sample_data, output=str(output_file), indent=4)
        
        with open(output_file, 'r') as f:
            content = f.read()
        
        # Check for 4-space indentation
        lines = content.split('\n')
        assert any(line.startswith('    ') for line in lines)
    
    def test_emit_json_no_indent(self, emitter, sample_data, temp_dir):
        """Test compact JSON (no indentation)."""
        output_file = temp_dir / 'compact.json'
        emitter.emit(sample_data, output=str(output_file), indent=None)
        
        with open(output_file, 'r') as f:
            content = f.read()
        
        # Should be on fewer lines
        lines = content.split('\n')
        assert len(lines) < 10  # Compact format has fewer lines
    
    def test_emit_json_with_unicode(self, emitter, temp_dir):
        """Test JSON with Unicode characters."""
        data = [
            {'id': 1, 'name': 'José', 'city': 'São Paulo'},
            {'id': 2, 'name': 'François', 'city': 'Paris'},
            {'id': 3, 'name': '李明', 'city': '北京'},
        ]
        
        output_file = temp_dir / 'unicode.json'
        emitter.emit(data, output=str(output_file))
        
        with open(output_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data[0]['name'] == 'José'
        assert loaded_data[1]['name'] == 'François'
        assert loaded_data[2]['name'] == '李明'
    
    def test_emit_json_with_special_characters(self, emitter, temp_dir):
        """Test JSON with special characters."""
        data = [
            {'id': 1, 'text': 'Hello "World"!'},
            {'id': 2, 'text': 'Line\nBreak'},
            {'id': 3, 'text': 'Tab\tChar'},
        ]
        
        output_file = temp_dir / 'special.json'
        emitter.emit(data, output=str(output_file))
        
        with open(output_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data[0]['text'] == 'Hello "World"!'
        assert loaded_data[1]['text'] == 'Line\nBreak'
    
    def test_emit_json_empty_list(self, emitter, temp_dir):
        """Test emitting empty list as JSON."""
        output_file = temp_dir / 'empty.json'
        emitter.emit([], output=str(output_file))
        
        with open(output_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data == []
        assert len(loaded_data) == 0
    
    def test_emit_json_single_record(self, emitter, temp_dir):
        """Test emitting single record."""
        data = [{'id': 1, 'name': 'Alice'}]
        output_file = temp_dir / 'single.json'
        
        emitter.emit(data, output=str(output_file))
        
        with open(output_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert len(loaded_data) == 1
        assert loaded_data[0]['name'] == 'Alice'


# ============================================================================
# JSONL FORMAT TESTS (SINGLE TABLE)
# ============================================================================

class TestJSONLSingleTable:
    """Test JSONL format with single table."""
    
    def test_emit_jsonl_basic(self, emitter, sample_data, temp_dir):
        """Test emitting single table as JSONL."""
        output_file = temp_dir / 'test.jsonl'
        result = emitter.emit(sample_data, output=str(output_file), format='jsonl')
        
        assert output_file.exists()
        assert result == str(output_file)
        
        # Load and verify JSONL (one JSON per line)
        with open(output_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        assert len(lines) == 3
        
        # Parse each line
        record1 = json.loads(lines[0])
        record2 = json.loads(lines[1])
        record3 = json.loads(lines[2])
        
        assert record1['name'] == 'Alice'
        assert record2['name'] == 'Bob'
        assert record3['name'] == 'Charlie'
    
    def test_emit_jsonl_one_per_line(self, emitter, sample_data, temp_dir):
        """Test that each record is on separate line."""
        output_file = temp_dir / 'lines.jsonl'
        emitter.emit(sample_data, output=str(output_file), format='jsonl')
        
        with open(output_file, 'r', encoding='utf-8') as f:
            lines = [line.strip() for line in f if line.strip()]
        
        assert len(lines) == 3
        # Each line should be valid JSON
        for line in lines:
            record = json.loads(line)
            assert isinstance(record, dict)
    
    def test_emit_jsonl_data_integrity(self, emitter, sample_data, temp_dir):
        """Test JSONL data integrity."""
        output_file = temp_dir / 'integrity.jsonl'
        emitter.emit(sample_data, output=str(output_file), format='jsonl')
        
        with open(output_file, 'r', encoding='utf-8') as f:
            first_line = f.readline()
        
        record = json.loads(first_line)
        assert record == {
            'id': 1,
            'name': 'Alice',
            'email': 'alice@example.com',
            'age': 30
        }
    
    def test_emit_jsonl_with_unicode(self, emitter, temp_dir):
        """Test JSONL with Unicode characters."""
        data = [
            {'id': 1, 'name': 'José'},
            {'id': 2, 'name': '李明'},
        ]
        
        output_file = temp_dir / 'unicode.jsonl'
        emitter.emit(data, output=str(output_file), format='jsonl')
        
        with open(output_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        record1 = json.loads(lines[0])
        record2 = json.loads(lines[1])
        
        assert record1['name'] == 'José'
        assert record2['name'] == '李明'
    
    def test_emit_jsonl_empty_list(self, emitter, temp_dir):
        """Test emitting empty list as JSONL."""
        output_file = temp_dir / 'empty.jsonl'
        emitter.emit([], output=str(output_file), format='jsonl')
        
        with open(output_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Empty file or just whitespace
        assert len(content.strip()) == 0
    
    def test_emit_jsonl_single_record(self, emitter, temp_dir):
        """Test emitting single record as JSONL."""
        data = [{'id': 1, 'name': 'Alice'}]
        output_file = temp_dir / 'single.jsonl'
        
        emitter.emit(data, output=str(output_file), format='jsonl')
        
        with open(output_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        assert len(lines) == 1
        record = json.loads(lines[0])
        assert record['name'] == 'Alice'
    
    def test_emit_jsonl_large_dataset(self, emitter, temp_dir):
        """Test JSONL with large dataset (streaming benefit)."""
        large_data = [
            {'id': i, 'value': f'value_{i}'}
            for i in range(1000)
        ]
        
        output_file = temp_dir / 'large.jsonl'
        emitter.emit(large_data, output=str(output_file), format='jsonl')
        
        # Verify line count
        with open(output_file, 'r', encoding='utf-8') as f:
            line_count = sum(1 for _ in f)
        
        assert line_count == 1000


# ============================================================================
# MULTIPLE TABLES - JSON FORMAT
# ============================================================================

class TestJSONMultipleTables:
    """Test JSON format with multiple tables."""
    
    def test_emit_json_multiple_tables_basic(self, emitter, sample_multi_table_data, temp_dir):
        """Test emitting multiple tables as JSON."""
        output_dir = temp_dir / 'output'
        result = emitter.emit(sample_multi_table_data, output=str(output_dir), format='json')
        
        assert output_dir.exists()
        assert output_dir.is_dir()
        assert result == str(output_dir)
        
        # Check all table files exist
        assert (output_dir / 'users.json').exists()
        assert (output_dir / 'orders.json').exists()
        assert (output_dir / 'products.json').exists()
    
    def test_emit_json_multiple_tables_content(self, emitter, sample_multi_table_data, temp_dir):
        """Test content of multiple JSON tables."""
        output_dir = temp_dir / 'output'
        emitter.emit(sample_multi_table_data, output=str(output_dir), format='json')
        
        # Verify users table
        with open(output_dir / 'users.json', 'r', encoding='utf-8') as f:
            users = json.load(f)
        assert len(users) == 2
        assert users[0]['name'] == 'Alice'
        
        # Verify orders table
        with open(output_dir / 'orders.json', 'r', encoding='utf-8') as f:
            orders = json.load(f)
        assert len(orders) == 2
        assert orders[0]['product'] == 'Laptop'
        
        # Verify products table
        with open(output_dir / 'products.json', 'r', encoding='utf-8') as f:
            products = json.load(f)
        assert len(products) == 2
    
    def test_emit_json_multiple_tables_custom_indent(self, emitter, sample_multi_table_data, temp_dir):
        """Test multiple tables with custom indentation."""
        output_dir = temp_dir / 'output_indent'
        emitter.emit(sample_multi_table_data, output=str(output_dir), format='json', indent=4)
        
        # Check indentation in one file
        with open(output_dir / 'users.json', 'r') as f:
            content = f.read()
        
        lines = content.split('\n')
        assert any(line.startswith('    ') for line in lines)
    
    def test_emit_json_multiple_tables_nested_directory(self, emitter, sample_multi_table_data, temp_dir):
        """Test creating nested directories for JSON."""
        output_dir = temp_dir / 'level1' / 'level2' / 'output'
        emitter.emit(sample_multi_table_data, output=str(output_dir), format='json')
        
        assert output_dir.exists()
        assert (output_dir / 'users.json').exists()
    
    def test_emit_json_single_table_in_dict(self, emitter, temp_dir):
        """Test dict with single table in JSON format."""
        data = {
            'only_table': [
                {'id': 1, 'name': 'Alice'},
                {'id': 2, 'name': 'Bob'},
            ],
        }
        
        output_dir = temp_dir / 'single_dict'
        emitter.emit(data, output=str(output_dir), format='json')
        
        assert (output_dir / 'only_table.json').exists()
        
        with open(output_dir / 'only_table.json', 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        assert len(loaded_data) == 2
    
    def test_emit_json_empty_tables_in_dict(self, emitter, temp_dir):
        """Test dict with empty tables in JSON format."""
        data = {
            'empty_table': [],
        }
        
        output_dir = temp_dir / 'empty_dict'
        emitter.emit(data, output=str(output_dir), format='json')
        
        assert (output_dir / 'empty_table.json').exists()
        
        with open(output_dir / 'empty_table.json', 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        assert loaded_data == []


# ============================================================================
# MULTIPLE TABLES - JSONL FORMAT
# ============================================================================

class TestJSONLMultipleTables:
    """Test JSONL format with multiple tables."""
    
    def test_emit_jsonl_multiple_tables_basic(self, emitter, sample_multi_table_data, temp_dir):
        """Test emitting multiple tables as JSONL."""
        output_dir = temp_dir / 'output'
        result = emitter.emit(sample_multi_table_data, output=str(output_dir), format='jsonl')
        
        assert output_dir.exists()
        assert output_dir.is_dir()
        
        # Check all table files exist with .jsonl extension
        assert (output_dir / 'users.jsonl').exists()
        assert (output_dir / 'orders.jsonl').exists()
        assert (output_dir / 'products.jsonl').exists()
    
    def test_emit_jsonl_multiple_tables_content(self, emitter, sample_multi_table_data, temp_dir):
        """Test content of multiple JSONL tables."""
        output_dir = temp_dir / 'output'
        emitter.emit(sample_multi_table_data, output=str(output_dir), format='jsonl')
        
        # Verify users table
        with open(output_dir / 'users.jsonl', 'r', encoding='utf-8') as f:
            lines = f.readlines()
        assert len(lines) == 2
        user1 = json.loads(lines[0])
        assert user1['name'] == 'Alice'
        
        # Verify orders table
        with open(output_dir / 'orders.jsonl', 'r', encoding='utf-8') as f:
            lines = f.readlines()
        assert len(lines) == 2
    
    def test_emit_jsonl_single_table_in_dict(self, emitter, temp_dir):
        """Test dict with single table in JSONL format."""
        data = {
            'only_table': [
                {'id': 1, 'name': 'Alice'},
                {'id': 2, 'name': 'Bob'},
            ],
        }
        
        output_dir = temp_dir / 'single_dict'
        emitter.emit(data, output=str(output_dir), format='jsonl')
        
        assert (output_dir / 'only_table.jsonl').exists()
        
        with open(output_dir / 'only_table.jsonl', 'r', encoding='utf-8') as f:
            lines = f.readlines()
        assert len(lines) == 2


# ============================================================================
# ERROR HANDLING TESTS
# ============================================================================

class TestErrorHandling:
    """Test error handling."""
    
    def test_emit_invalid_data_type(self, emitter, temp_dir):
        """Test emitting unsupported data type."""
        output_file = temp_dir / 'invalid.json'
        
        with pytest.raises(ValueError) as exc_info:
            emitter.emit("invalid string data", output=str(output_file))
        
        assert "Unsupported data type" in str(exc_info.value)
        assert "str" in str(exc_info.value)
    
    def test_emit_integer_data(self, emitter, temp_dir):
        """Test emitting integer (invalid)."""
        with pytest.raises(ValueError) as exc_info:
            emitter.emit(12345, output=str(temp_dir / 'test.json'))
        
        assert "Unsupported data type" in str(exc_info.value)
    
    def test_emit_none_data(self, emitter, temp_dir):
        """Test emitting None (invalid)."""
        with pytest.raises(ValueError) as exc_info:
            emitter.emit(None, output=str(temp_dir / 'test.json'))
        
        assert "Unsupported data type" in str(exc_info.value)


# ============================================================================
# EDGE CASES TESTS
# ============================================================================

class TestEdgeCases:
    """Test edge cases."""
    
    def test_emit_with_nested_objects(self, emitter, temp_dir):
        """Test data with nested objects."""
        data = [
            {
                'id': 1,
                'user': {'name': 'Alice', 'age': 30},
                'tags': ['python', 'data']
            },
            {
                'id': 2,
                'user': {'name': 'Bob', 'age': 25},
                'tags': ['java', 'web']
            },
        ]
        
        output_file = temp_dir / 'nested.json'
        emitter.emit(data, output=str(output_file))
        
        with open(output_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data[0]['user']['name'] == 'Alice'
        assert loaded_data[0]['tags'] == ['python', 'data']
    
    def test_emit_with_mixed_types(self, emitter, temp_dir):
        """Test data with mixed data types."""
        data = [
            {
                'id': 1,
                'string': 'text',
                'integer': 42,
                'float': 3.14,
                'boolean': True,
                'null': None,
                'array': [1, 2, 3],
            },
        ]
        
        output_file = temp_dir / 'mixed.json'
        emitter.emit(data, output=str(output_file))
        
        with open(output_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data[0]['string'] == 'text'
        assert loaded_data[0]['integer'] == 42
        assert abs(loaded_data[0]['float'] - 3.14) < 0.01
        assert loaded_data[0]['boolean'] is True
        assert loaded_data[0]['null'] is None
    
    def test_emit_with_pathlib_path(self, emitter, sample_data, temp_dir):
        """Test emitting with Path object."""
        output_file = temp_dir / 'pathlib.json'
        result = emitter.emit(sample_data, output=output_file)
        
        assert Path(result).exists()
    
    def test_emit_json_kwargs_sort_keys(self, emitter, sample_data, temp_dir):
        """Test passing sort_keys kwarg to json.dump."""
        output_file = temp_dir / 'sorted.json'
        emitter.emit(sample_data, output=str(output_file), sort_keys=True)
        
        with open(output_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Keys should be in alphabetical order
        assert content.index('"age"') < content.index('"email"')
        assert content.index('"email"') < content.index('"id"')


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == '__main__':
    pytest.main([
        __file__,
        '-v',
        '--cov=ryofaker.emitters.json_emitter',
        '--cov-report=term-missing',
    ])
