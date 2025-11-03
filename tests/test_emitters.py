"""
Emitter Tests
=============

Test output format emitters (DataFrame, Parquet, CSV, JSON, SQL, PySpark).
Tests the emitter classes directly without RyoFaker schema generation.
"""

import pytest
import tempfile
import os
import pandas as pd
import json
from pathlib import Path
from faker import Faker


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def sample_data():
    """Generate sample data using Faker."""
    fake = Faker()
    return [
        {'id': fake.uuid4(), 'name': fake.name(), 'email': fake.email()}
        for _ in range(100)
    ]


@pytest.fixture
def sample_multi_table_data():
    """Generate multi-table sample data."""
    fake = Faker()
    return {
        'users': [
            {'id': fake.uuid4(), 'name': fake.name(), 'email': fake.email()}
            for _ in range(100)
        ],
        'products': [
            {'id': fake.uuid4(), 'name': fake.catch_phrase(), 'price': str(fake.pydecimal(2, 2, True))}
            for _ in range(50)
        ]
    }


# ============================================================================
# PANDAS EMITTER TESTS
# ============================================================================

class TestDataFrameEmitter:
    """Test Pandas DataFrame emitter."""
    
    def test_dataframe_single_table(self, sample_data):
        """Test DataFrame generation from single table."""
        from ryofaker.emitters.pandas_emitter import DataFrameEmitter
        
        emitter = DataFrameEmitter()
        df = emitter.emit(sample_data)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 100
        assert list(df.columns) == ['id', 'name', 'email']
    
    def test_dataframe_multiple_tables(self, sample_multi_table_data):
        """Test DataFrame generation from multiple tables."""
        from ryofaker.emitters.pandas_emitter import DataFrameEmitter
        
        emitter = DataFrameEmitter()
        result = emitter.emit(sample_multi_table_data)
        
        assert isinstance(result, dict)
        assert 'users' in result
        assert 'products' in result
        assert isinstance(result['users'], pd.DataFrame)
        assert len(result['users']) == 100
        assert len(result['products']) == 50
    
    def test_dataframe_with_optimization(self, sample_data):
        """Test DataFrame with dtype optimization."""
        from ryofaker.emitters.pandas_emitter import DataFrameEmitter
        
        emitter = DataFrameEmitter()
        df = emitter.emit(sample_data, optimize_dtypes=True)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 100
    
    def test_dataframe_memory_usage(self, sample_data):
        """Test memory usage statistics."""
        from ryofaker.emitters.pandas_emitter import DataFrameEmitter
        
        emitter = DataFrameEmitter()
        df = emitter.emit(sample_data)
        stats = emitter.get_memory_usage(df)
        
        assert 'total_bytes' in stats
        assert 'total_mb' in stats
        assert stats['total_bytes'] > 0


# ============================================================================
# PARQUET EMITTER TESTS
# ============================================================================

class TestParquetEmitter:
    """Test Parquet file emitter."""
    
    def test_parquet_single_file(self, sample_data):
        """Test writing single table to Parquet."""
        from ryofaker.emitters.parquet_emitter import ParquetEmitter
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / 'users.parquet'
            
            emitter = ParquetEmitter()
            result = emitter.emit(sample_data, output=str(output_path))
            
            assert Path(result).exists()
            
            # Read back and verify
            df = pd.read_parquet(output_path)
            assert len(df) == 100
            assert list(df.columns) == ['id', 'name', 'email']
    
    def test_parquet_multiple_tables(self, sample_multi_table_data):
        """Test writing multiple tables to Parquet."""
        from ryofaker.emitters.parquet_emitter import ParquetEmitter
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / 'output'
            
            emitter = ParquetEmitter()
            result = emitter.emit(sample_multi_table_data, output=str(output_dir))
            
            assert Path(result).is_dir()
            assert (output_dir / 'users.parquet').exists()
            assert (output_dir / 'products.parquet').exists()
            
            # Verify content
            users_df = pd.read_parquet(output_dir / 'users.parquet')
            assert len(users_df) == 100
    
    def test_parquet_compression(self, sample_data):
        """Test Parquet with gzip compression."""
        from ryofaker.emitters.parquet_emitter import ParquetEmitter
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / 'compressed.parquet'
            
            emitter = ParquetEmitter()
            emitter.emit(sample_data, output=str(output_path), compression='gzip')
            
            assert output_path.exists()
            df = pd.read_parquet(output_path)
            assert len(df) == 100


# ============================================================================
# CSV EMITTER TESTS
# ============================================================================

class TestCSVEmitter:
    """Test CSV file emitter."""
    
    def test_csv_single_file(self, sample_data):
        """Test writing single table to CSV."""
        from ryofaker.emitters.csv_emitter import CSVEmitter
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / 'users.csv'
            
            emitter = CSVEmitter()
            result = emitter.emit(sample_data, output=str(output_path))
            
            assert Path(result).exists()
            
            # Read back and verify
            df = pd.read_csv(output_path)
            assert len(df) == 100
            assert list(df.columns) == ['id', 'name', 'email']
    
    def test_csv_multiple_tables(self, sample_multi_table_data):
        """Test writing multiple tables to CSV."""
        from ryofaker.emitters.csv_emitter import CSVEmitter
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / 'output'
            
            emitter = CSVEmitter()
            result = emitter.emit(sample_multi_table_data, output=str(output_dir))
            
            assert Path(result).is_dir()
            assert (output_dir / 'users.csv').exists()
            assert (output_dir / 'products.csv').exists()


# ============================================================================
# JSON EMITTER TESTS
# ============================================================================

class TestJSONEmitter:
    """Test JSON file emitter."""
    
    def test_json_single_file(self, sample_data):
        """Test writing single table to JSON."""
        from ryofaker.emitters.json_emitter import JSONEmitter
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / 'users.json'
            
            emitter = JSONEmitter()
            result = emitter.emit(sample_data, output=str(output_path))
            
            assert Path(result).exists()
            
            # Read back and verify
            with open(output_path, 'r') as f:
                data = json.load(f)
            
            assert len(data) == 100
            assert all('id' in item for item in data)
    
    def test_json_multiple_tables(self, sample_multi_table_data):
        """Test writing multiple tables to JSON."""
        from ryofaker.emitters.json_emitter import JSONEmitter
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / 'output'
            
            emitter = JSONEmitter()
            result = emitter.emit(sample_multi_table_data, output=str(output_dir))
            
            assert Path(result).is_dir()
            assert (output_dir / 'users.json').exists()
            assert (output_dir / 'products.json').exists()
    
    def test_json_pretty_print(self, sample_data):
        """Test JSON with pretty printing."""
        from ryofaker.emitters.json_emitter import JSONEmitter
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / 'pretty.json'
            
            emitter = JSONEmitter()
            emitter.emit(sample_data[:5], output=str(output_path), indent=2)
            
            # Verify file is readable
            with open(output_path, 'r') as f:
                content = f.read()
            
            assert '\n' in content  # Pretty printed


# ============================================================================
# PYSPARK EMITTER TESTS
# ============================================================================

class TestPySparkEmitter:
    """Test PySpark DataFrame emitter (with mocking)."""
    
    @pytest.mark.skipif(True, reason="PySpark requires Java - skipping in CI")
    def test_pyspark_basic(self, sample_data):
        """Test PySpark DataFrame creation (mocked)."""
        try:
            from ryofaker.emitters.pyspark_emitter import PySparkEmitter
            from unittest.mock import MagicMock
            
            mock_spark = MagicMock()
            emitter = PySparkEmitter(spark=mock_spark)
            
            # This would fail without proper Spark setup
            # Just test that the emitter exists
            assert emitter is not None
        except ImportError:
            pytest.skip("PySpark not installed")


# ============================================================================
# SQL EMITTER TESTS (FULLY FIXED)
# ============================================================================

class TestSQLEmitter:
    """Test SQL INSERT emitter."""
    
    def test_sql_single_table(self, sample_data):
        """Test SQL INSERT generation for single table."""
        from ryofaker.emitters.sql_emitter import SQLEmitter
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / 'insert.sql'
            
            emitter = SQLEmitter()
            result = emitter.emit(sample_data[:10], output=str(output_path), table_name='users')
            
            assert Path(result).exists()
            
            # Read and verify SQL
            with open(output_path, 'r') as f:
                sql = f.read()
            
            # Verify SQL structure
            assert 'INSERT INTO users' in sql
            assert 'VALUES' in sql
            
            # Count rows - SQL format is: VALUES\n(...),\n(...),\n(...);
            if 'VALUES' in sql:
                values_section = sql.split('VALUES')[1].split(';')[0]
                row_count = values_section.count('(')
                assert row_count == 10, f"Expected 10 rows, found {row_count}"
    
    def test_sql_multiple_tables(self, sample_multi_table_data):
        """Test SQL INSERT generation for multiple tables (combined file)."""
        from ryofaker.emitters.sql_emitter import SQLEmitter
        
        # Take only first 5 rows from each table
        small_data = {
            'users': sample_multi_table_data['users'][:5],
            'products': sample_multi_table_data['products'][:5]
        }
        
        with tempfile.TemporaryDirectory() as tmpdir:
            # ✅ FIX: Use file path, not directory path
            output_file = Path(tmpdir) / 'multi_table.sql'
            
            emitter = SQLEmitter()
            result = emitter.emit(small_data, output=str(output_file))
            
            assert Path(result).exists()
            
            # Read SQL
            with open(result, 'r') as f:
                sql = f.read()
            
            # Verify both tables are present in combined file
            assert 'INSERT INTO users' in sql
            assert 'INSERT INTO products' in sql
            assert 'BEGIN TRANSACTION' in sql
            assert 'COMMIT' in sql
    
    def test_sql_single_table_basic_verification(self, sample_data):
        """Test SQL with basic content verification."""
        from ryofaker.emitters.sql_emitter import SQLEmitter
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / 'simple.sql'
            
            emitter = SQLEmitter()
            emitter.emit(sample_data[:5], output=str(output_path), table_name='test_table')
            
            # Read SQL
            with open(output_path, 'r') as f:
                sql = f.read()
            
            # Basic checks
            assert 'INSERT INTO test_table' in sql
            assert 'VALUES' in sql
            assert sql.count('(') >= 5  # At least 5 opening parentheses for 5 rows


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class TestEmitterIntegration:
    """Test integration between different emitters."""
    
    def test_dataframe_to_parquet_workflow(self, sample_data):
        """Test workflow: data -> DataFrame -> Parquet."""
        from ryofaker.emitters.pandas_emitter import DataFrameEmitter
        from ryofaker.emitters.parquet_emitter import ParquetEmitter
        
        # Step 1: Create DataFrame
        df_emitter = DataFrameEmitter()
        df = df_emitter.emit(sample_data)
        
        # Step 2: Write to Parquet
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / 'output.parquet'
            
            parquet_emitter = ParquetEmitter()
            parquet_emitter.emit(df.to_dict('records'), output=str(output_path))
            
            # Verify
            loaded_df = pd.read_parquet(output_path)
            assert len(loaded_df) == 100
    
    def test_dataframe_to_csv_workflow(self, sample_data):
        """Test workflow: data -> DataFrame -> CSV."""
        from ryofaker.emitters.pandas_emitter import DataFrameEmitter
        from ryofaker.emitters.csv_emitter import CSVEmitter
        
        # Step 1: Create DataFrame
        df_emitter = DataFrameEmitter()
        df = df_emitter.emit(sample_data)
        
        # Step 2: Write to CSV
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / 'output.csv'
            
            csv_emitter = CSVEmitter()
            csv_emitter.emit(df.to_dict('records'), output=str(output_path))
            
            # Verify
            loaded_df = pd.read_csv(output_path)
            assert len(loaded_df) == 100
    
    def test_dataframe_to_json_workflow(self, sample_data):
        """Test workflow: data -> DataFrame -> JSON."""
        from ryofaker.emitters.pandas_emitter import DataFrameEmitter
        from ryofaker.emitters.json_emitter import JSONEmitter
        
        # Step 1: Create DataFrame
        df_emitter = DataFrameEmitter()
        df = df_emitter.emit(sample_data)
        
        # Step 2: Write to JSON
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / 'output.json'
            
            json_emitter = JSONEmitter()
            json_emitter.emit(df.to_dict('records'), output=str(output_path))
            
            # Verify
            with open(output_path, 'r') as f:
                loaded_data = json.load(f)
            assert len(loaded_data) == 100


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
