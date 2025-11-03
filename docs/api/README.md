
# API Reference

Complete API documentation for RyoFaker.

## Core Classes

- [RyoFaker](core.md#ryofaker) - Main class for data generation
- [SchemaGenerator](core.md#schemagenerator) - Schema-based generation
- [SeedManager](core.md#seedmanager) - Seed management

## Providers

### Standard Providers
- [Person](providers.md#person) - Names, emails, addresses
- [Company](providers.md#company) - Company names, job titles
- [Internet](providers.md#internet) - URLs, emails, IPs
- [DateTime](providers.md#datetime) - Dates and timestamps

### Enterprise Providers
- [Indian Identity](providers.md#indian-identity) - PAN, Aadhaar, GSTIN
- [Telecom](providers.md#telecom) - IMEI, IMSI, MSISDN
- [Healthcare](providers.md#healthcare) - MRN, NPI, ICD-10
- [Banking](providers.md#banking) - Account numbers, SWIFT
- [Retail](providers.md#retail) - SKU, UPC, barcodes

### Testing Providers
- [Edge Cases](providers.md#edge-cases) - Boundary values, special characters
- [Stress Testing](providers.md#stress) - Large datasets, deep structures
- [Regression](providers.md#regression) - Fixed seeded datasets

## Schema Syntax

See [Schema Reference](schema.md) for complete schema syntax.

## Output Formats

- [DataFrame](emitters.md#dataframe) - pandas DataFrame
- [CSV](emitters.md#csv) - Comma-separated values
- [Parquet](emitters.md#parquet) - Apache Parquet
- [JSON](emitters.md#json) - JavaScript Object Notation
- [SQL](emitters.md#sql) - SQL INSERT statements

## Utilities

- [Validation](utils.md#validation) - Data quality checks
- [Profiling](utils.md#profiling) - Dataset statistics
- [Progress](utils.md#progress) - Progress tracking

## CLI Reference

ryofaker --help
ryofaker generate <schema> [options]
ryofaker list-providers
ryofaker version



## Method Index

### RyoFaker Methods

Basic generation
rf.name()
rf.email()
rf.phone_number()
rf.address()

Numbers
rf.random_int(min, max)
rf.pydecimal(left_digits, right_digits)
rf.pyfloat(min_value, max_value)

Dates
rf.date_time()
rf.date()
rf.time()

Enterprise
rf.pan()
rf.aadhaar()
rf.imei()
rf.mrn()

Schema-driven
rf.generate_from_schema(schema, rows)
rf.seed_instance(seed)



See individual pages for detailed documentation.