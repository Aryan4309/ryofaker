#!/usr/bin/env python3
"""
RyoFaker Schema-Driven Generation Example
==========================================

Advanced examples using schema-based data generation.

Run:
    python schema_driven.py
"""

import json
import os
from pathlib import Path
from ryofaker import RyoFaker


def example_simple_schema():
    """Example 1: Simple single-table schema."""
    print("=" * 60)
    print("Example 1: Simple Schema")
    print("=" * 60)
    
    rf = RyoFaker()
    
    schema = {
        'users': {
            'id': 'uuid4',
            'name': 'name',
            'email': 'email',
            'age': {'type': 'random_int', 'min': 18, 'max': 80},
            'created_at': 'date_time_this_year',
        }
    }
    
    result = rf.generate_from_schema(schema, rows=10)
    
    print(f"Generated {len(result['users'])} users")
    print("\nFirst 3 users:")
    for user in result['users'][:3]:
        print(f"  {user['name']} ({user['age']}) - {user['email']}")
    print()


def example_multi_table_schema():
    """Example 2: Multi-table schema with relationships."""
    print("=" * 60)
    print("Example 2: Multi-Table Schema with Relationships")
    print("=" * 60)
    
    rf = RyoFaker()
    
    schema = {
        'customers': {
            'id': 'uuid4',
            'name': 'name',
            'email': 'email',
            'phone': 'phone_number',
        },
        'products': {
            'id': 'uuid4',
            'name': 'catch_phrase',
            'price': {'type': 'pydecimal', 'left_digits': 3, 'right_digits': 2},
            'stock': {'type': 'random_int', 'min': 0, 'max': 1000},
        },
        'orders': {
            'id': 'uuid4',
            'customer_id': {'type': 'foreign_key', 'references': 'customers.id'},
            'order_date': 'date_time_this_month',
            'total': {'type': 'pydecimal', 'left_digits': 4, 'right_digits': 2},
        },
    }
    
    result = rf.generate_from_schema(schema, rows={
        'customers': 20,
        'products': 50,
        'orders': 100,
    })
    
    print(f"Generated:")
    print(f"  - {len(result['customers'])} customers")
    print(f"  - {len(result['products'])} products")
    print(f"  - {len(result['orders'])} orders")
    
    # Verify relationships
    customer_ids = {c['id'] for c in result['customers']}
    order_customer_ids = {o['customer_id'] for o in result['orders']}
    
    print(f"\nRelationship integrity:")
    print(f"  All order customer_ids valid: {order_customer_ids.issubset(customer_ids)}")
    print()


def example_load_schema_from_file():
    """Example 3: Load schema from JSON file."""
    print("=" * 60)
    print("Example 3: Load Schema from File")
    print("=" * 60)
    
    rf = RyoFaker()
    
    # Path to schema file
    schema_path = Path(__file__).parent / 'schemas' / 'customer_order.json'
    
    # Load schema
    with open(schema_path, 'r') as f:
        schema = json.load(f)
    
    print(f"Loaded schema from: {schema_path}")
    print(f"Tables in schema: {', '.join(schema.keys())}")
    
    # Generate data
    result = rf.generate_from_schema(schema, rows={
        'customers': 50,
        'products': 100,
        'orders': 200,
        'order_items': 500,
    })
    
    print(f"\nGenerated data:")
    for table_name, records in result.items():
        print(f"  {table_name}: {len(records)} records")
    print()


def example_export_to_files():
    """Example 4: Export generated data to files."""
    print("=" * 60)
    print("Example 4: Export to Multiple Formats")
    print("=" * 60)
    
    rf = RyoFaker()
    
    schema = {
        'users': {
            'id': 'uuid4',
            'name': 'name',
            'email': 'email',
            'age': {'type': 'random_int', 'min': 18, 'max': 80},
        }
    }
    
    # Create output directory
    output_dir = Path(__file__).parent / 'output'
    output_dir.mkdir(exist_ok=True)
    
    # Generate to DataFrame
    print("Generating to DataFrame...")
    df_result = rf.generate_from_schema(schema, rows=100, output='dataframe')
    
    try:
        import pandas as pd
        
        df = df_result['users']
        
        # Export to CSV
        csv_path = output_dir / 'users.csv'
        df.to_csv(csv_path, index=False)
        print(f"  ✓ Exported to CSV: {csv_path}")
        
        # Export to JSON
        json_path = output_dir / 'users.json'
        df.to_json(json_path, orient='records', indent=2)
        print(f"  ✓ Exported to JSON: {json_path}")
        
        # Export to Parquet
        parquet_path = output_dir / 'users.parquet'
        df.to_parquet(parquet_path, index=False)
        print(f"  ✓ Exported to Parquet: {parquet_path}")
        
        print(f"\nAll files exported to: {output_dir}")
        
    except ImportError:
        print("  pandas not installed. Install with: pip install pandas pyarrow")
    print()


def example_complex_constraints():
    """Example 5: Complex constraints and nullable fields."""
    print("=" * 60)
    print("Example 5: Complex Constraints")
    print("=" * 60)
    
    rf = RyoFaker()
    
    schema = {
        'employees': {
            'id': 'uuid4',
            'first_name': 'first_name',
            'last_name': 'last_name',
            'middle_name': {'type': 'first_name', 'nullable': True, 'null_probability': 0.3},
            'email': 'email',
            'age': {'type': 'random_int', 'min': 22, 'max': 65},
            'salary': {'type': 'pydecimal', 'left_digits': 5, 'right_digits': 2, 'min': 30000, 'max': 200000},
            'department': {'type': 'random_element', 'elements': ['Engineering', 'Sales', 'Marketing', 'HR']},
            'is_active': {'type': 'pybool'},
        }
    }
    
    result = rf.generate_from_schema(schema, rows=50)
    
    employees = result['employees']
    
    print(f"Generated {len(employees)} employees")
    
    # Statistics
    null_middle_names = sum(1 for e in employees if e.get('middle_name') is None)
    active_count = sum(1 for e in employees if e['is_active'])
    
    print(f"\nStatistics:")
    print(f"  Employees with no middle name: {null_middle_names} ({null_middle_names/len(employees)*100:.1f}%)")
    print(f"  Active employees: {active_count} ({active_count/len(employees)*100:.1f}%)")
    
    # Department distribution
    from collections import Counter
    dept_counts = Counter(e['department'] for e in employees)
    print(f"\nDepartment distribution:")
    for dept, count in dept_counts.items():
        print(f"  {dept}: {count}")
    print()


def main():
    """Run all schema-driven examples."""
    print("\n" + "=" * 60)
    print("RyoFaker Schema-Driven Generation Examples")
    print("=" * 60 + "\n")
    
    example_simple_schema()
    example_multi_table_schema()
    example_load_schema_from_file()
    example_export_to_files()
    example_complex_constraints()
    
    print("=" * 60)
    print("Schema examples completed successfully!")
    print("=" * 60)


if __name__ == '__main__':
    main()
