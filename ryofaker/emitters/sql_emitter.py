"""
SQL Emitter - SQL INSERT Statement Generator
=============================================

Generate SQL INSERT statements from data.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union


class SQLEmitter:
    """
    Generate SQL INSERT statements.
    
    Features:
    - Multi-row INSERT optimization
    - Database-specific syntax (MySQL, PostgreSQL, Oracle, SQL Server)
    - Batch size control
    - Transaction wrapping
    
    Example:
        >>> emitter = SQLEmitter()
        >>> 
        >>> # Generate SQL file
        >>> emitter.emit(data, output='insert.sql', table_name='customers')
        >>> 
        >>> # Database-specific syntax
        >>> emitter.emit(data, output='insert.sql', dialect='postgresql')
    """
    
    def emit(
        self,
        data: Union[List[Dict], Dict[str, List[Dict]]],
        output: str,
        table_name: Optional[str] = None,
        dialect: str = 'standard',
        batch_size: int = 1000,
        use_transactions: bool = True,
        **kwargs: Any,
    ) -> str:
        """
        Generate SQL INSERT statements.
        
        Args:
            data: Data to convert to SQL
            output: Output file path
            table_name: Table name (required for single table)
            dialect: SQL dialect ('standard', 'mysql', 'postgresql', 'oracle', 'sqlserver')
            batch_size: Number of rows per INSERT statement
            use_transactions: Wrap in BEGIN/COMMIT transaction
            **kwargs: Additional parameters
        
        Returns:
            str: Output path
        
        Example:
            >>> emitter.emit(data, output='insert.sql', table_name='users', dialect='postgresql')
        """
        output_path = Path(output)
        
        # Single table
        if isinstance(data, list):
            if not table_name:
                raise ValueError("table_name is required for single table data")
            
            sql = self._generate_sql(table_name, data, dialect, batch_size, use_transactions)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(sql)
            
            return str(output_path)
        
        # Multiple tables
        elif isinstance(data, dict):
            all_sql = []
            
            for tbl_name, table_data in data.items():
                sql = self._generate_sql(tbl_name, table_data, dialect, batch_size, use_transactions=False)
                all_sql.append(sql)
            
            # Wrap all in single transaction if requested
            if use_transactions:
                final_sql = "BEGIN TRANSACTION;\n\n" + "\n\n".join(all_sql) + "\n\nCOMMIT;"
            else:
                final_sql = "\n\n".join(all_sql)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(final_sql)
            
            return str(output_path)
        
        else:
            raise ValueError(f"Unsupported data type: {type(data)}")
    
    def _generate_sql(
        self,
        table_name: str,
        data: List[Dict],
        dialect: str,
        batch_size: int,
        use_transactions: bool,
    ) -> str:
        """Generate SQL INSERT statements for a single table."""
        if not data:
            return f"-- No data for table {table_name}\n"
        
        sql_lines = []
        
        if use_transactions:
            sql_lines.append("BEGIN TRANSACTION;")
            sql_lines.append("")
        
        # Get column names from first record
        columns = list(data[0].keys())
        column_list = ", ".join(columns)
        
        # Generate INSERT statements in batches
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            
            # Build values list
            values_list = []
            for record in batch:
                values = [self._format_value(record.get(col), dialect) for col in columns]
                values_str = "(" + ", ".join(values) + ")"
                values_list.append(values_str)
            
            # Generate INSERT statement
            if dialect == 'mysql':
                insert_stmt = f"INSERT INTO {table_name} ({column_list}) VALUES\n"
                insert_stmt += ",\n".join(values_list) + ";"
            elif dialect == 'postgresql':
                insert_stmt = f"INSERT INTO {table_name} ({column_list}) VALUES\n"
                insert_stmt += ",\n".join(values_list) + ";"
            elif dialect == 'oracle':
                # Oracle: Use INSERT ALL syntax
                insert_stmt = "INSERT ALL\n"
                for vals in values_list:
                    insert_stmt += f"  INTO {table_name} ({column_list}) VALUES {vals}\n"
                insert_stmt += "SELECT 1 FROM DUAL;"
            else:
                # Standard SQL
                insert_stmt = f"INSERT INTO {table_name} ({column_list}) VALUES\n"
                insert_stmt += ",\n".join(values_list) + ";"
            
            sql_lines.append(insert_stmt)
            sql_lines.append("")
        
        if use_transactions:
            sql_lines.append("COMMIT;")
        
        return "\n".join(sql_lines)
    
    def _format_value(self, value: Any, dialect: str) -> str:
        """Format value for SQL."""
        if value is None:
            return "NULL"
        elif isinstance(value, bool):
            if dialect == 'postgresql':
                return "TRUE" if value else "FALSE"
            else:
                return "1" if value else "0"
        elif isinstance(value, (int, float)):
            return str(value)
        elif isinstance(value, str):
            # Escape single quotes
            escaped = value.replace("'", "''")
            return f"'{escaped}'"
        else:
            # Convert to string and escape
            escaped = str(value).replace("'", "''")
            return f"'{escaped}'"
    
    def __repr__(self) -> str:
        """String representation."""
        return "<SQLEmitter(format=sql)>"
