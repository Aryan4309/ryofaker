#!/usr/bin/env python3
"""
RyoFaker Quick Start Example
=============================

Basic examples showing RyoFaker's core functionality.

Run:
    python quickstart.py
"""

from ryofaker import RyoFaker


def example_basic_generation():
    """Example 1: Basic data generation."""
    print("=" * 60)
    print("Example 1: Basic Data Generation")
    print("=" * 60)
    
    rf = RyoFaker()
    
    # Generate basic data
    print(f"Name: {rf.name()}")
    print(f"Email: {rf.email()}")
    print(f"Phone: {rf.phone_number()}")
    print(f"Address: {rf.address()}")
    print(f"Company: {rf.company()}")
    print(f"Job Title: {rf.job()}")
    print()


def example_seeded_generation():
    """Example 2: Reproducible data with seeds."""
    print("=" * 60)
    print("Example 2: Seeded Generation (Reproducible)")
    print("=" * 60)
    
    # Generate with seed
    rf1 = RyoFaker()
    rf1.seed_instance(42)
    
    print("First run (seed=42):")
    for i in range(3):
        print(f"  {i+1}. {rf1.name()}")
    
    # Same seed = same results
    rf2 = RyoFaker()
    rf2.seed_instance(42)
    
    print("\nSecond run (seed=42) - Same results:")
    for i in range(3):
        print(f"  {i+1}. {rf2.name()}")
    print()


def example_localized_data():
    """Example 3: Localized data generation."""
    print("=" * 60)
    print("Example 3: Localized Data")
    print("=" * 60)
    
    # US locale
    rf_us = RyoFaker('en_US')
    print("US Data:")
    print(f"  Name: {rf_us.name()}")
    print(f"  Address: {rf_us.address()}")
    
    # Indian locale
    rf_in = RyoFaker('en_IN')
    print("\nIndian Data:")
    print(f"  Name: {rf_in.name()}")
    print(f"  Phone: {rf_in.phone_number()}")
    print()


def example_custom_providers():
    """Example 4: Custom enterprise providers."""
    print("=" * 60)
    print("Example 4: Enterprise Providers")
    print("=" * 60)
    
    rf = RyoFaker()
    
    # Indian identity documents
    print("Indian Identity Documents:")
    print(f"  PAN: {rf.pan()}")
    print(f"  Aadhaar: {rf.aadhaar()}")
    print(f"  GSTIN: {rf.gstin()}")
    print(f"  IFSC: {rf.ifsc()}")
    
    # Telecom identifiers
    print("\nTelecom Identifiers:")
    print(f"  IMEI: {rf.imei()}")
    print(f"  IMSI: {rf.imsi()}")
    
    # Healthcare identifiers
    print("\nHealthcare Identifiers:")
    print(f"  MRN: {rf.mrn()}")
    print(f"  NPI: {rf.npi()}")
    print(f"  ICD-10: {rf.icd10_code()}")
    print()


def example_bulk_generation():
    """Example 5: Bulk data generation."""
    print("=" * 60)
    print("Example 5: Bulk Data Generation")
    print("=" * 60)
    
    rf = RyoFaker()
    
    # Generate 100 users
    users = []
    for i in range(100):
        user = {
            'id': i + 1,
            'name': rf.name(),
            'email': rf.email(),
            'age': rf.random_int(18, 80),
            'city': rf.city(),
        }
        users.append(user)
    
    print(f"Generated {len(users)} users")
    print("\nFirst 5 users:")
    for user in users[:5]:
        print(f"  {user['id']}. {user['name']} ({user['age']}) - {user['email']}")
    print()


def example_edge_cases():
    """Example 6: Edge cases and testing data."""
    print("=" * 60)
    print("Example 6: Edge Cases for Testing")
    print("=" * 60)
    
    rf = RyoFaker()
    
    # Edge case strings
    print("Edge Case Strings:")
    print(f"  Max VARCHAR(255): {rf.max_varchar(255)[:50]}...")
    print(f"  Unicode Emoji: {rf.unicode_emoji()[:20]}")
    print(f"  SQL Injection: {rf.sql_injection()}")
    
    # Numeric edge cases
    print("\nNumeric Edge Cases:")
    print(f"  Max INT32: {rf.max_int32()}")
    print(f"  Min INT32: {rf.min_int32()}")
    print(f"  Float NaN: {rf.float_nan()}")
    print()


def example_data_to_dataframe():
    """Example 7: Export to pandas DataFrame."""
    print("=" * 60)
    print("Example 7: Export to DataFrame")
    print("=" * 60)
    
    try:
        import pandas as pd
        
        rf = RyoFaker()
        
        # Generate data
        data = []
        for _ in range(50):
            data.append({
                'name': rf.name(),
                'email': rf.email(),
                'age': rf.random_int(18, 80),
                'salary': float(rf.pydecimal(left_digits=5, right_digits=2)),
            })
        
        # Create DataFrame
        df = pd.DataFrame(data)
        
        print(f"Generated DataFrame with {len(df)} rows")
        print("\nDataFrame Info:")
        print(df.info())
        
        print("\nFirst 5 rows:")
        print(df.head())
        
        print("\nStatistics:")
        print(df.describe())
        
    except ImportError:
        print("pandas not installed. Install with: pip install pandas")
    print()


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("RyoFaker Quick Start Examples")
    print("=" * 60 + "\n")
    
    example_basic_generation()
    example_seeded_generation()
    example_localized_data()
    example_custom_providers()
    example_bulk_generation()
    example_edge_cases()
    example_data_to_dataframe()
    
    print("=" * 60)
    print("Examples completed successfully!")
    print("=" * 60)


if __name__ == '__main__':
    main()
