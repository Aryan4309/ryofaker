"""
Data Quality Tests
==================

Test data quality, uniqueness, and constraints.
Uses Faker directly to test data generation quality.
"""

import pytest
from faker import Faker
from datetime import datetime
import statistics


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def fake():
    """Create Faker instance."""
    return Faker()


# ============================================================================
# UNIQUENESS TESTS
# ============================================================================

class TestUniqueness:
    """Test unique constraint enforcement."""
    
    def test_unique_uuids(self, fake):
        """Test UUID uniqueness."""
        # Generate 1000 UUIDs
        ids = [fake.uuid4() for _ in range(1000)]
        
        # All IDs should be unique
        assert len(ids) == len(set(ids)), "UUIDs should all be unique"
    
    def test_unique_emails_manual(self, fake):
        """Test email uniqueness with manual deduplication."""
        # Generate unique emails manually
        emails = set()
        for _ in range(500):
            email = fake.unique.email()
            emails.add(email)
        
        # All emails should be unique
        assert len(emails) == 500, "All emails should be unique"
        
        # Clear unique tracking
        fake.unique.clear()
    
    def test_ssn_uniqueness(self, fake):
        """Test SSN uniqueness."""
        ssns = set()
        for _ in range(100):
            ssn = fake.unique.ssn()
            ssns.add(ssn)
        
        assert len(ssns) == 100, "All SSNs should be unique"
        fake.unique.clear()


# ============================================================================
# DATA TYPE TESTS
# ============================================================================

class TestDataTypes:
    """Test data type correctness."""
    
    def test_integer_types(self, fake):
        """Test integer generation."""
        for _ in range(100):
            value = fake.random_int(min=0, max=100)
            assert isinstance(value, int), "Value should be integer"
            assert 0 <= value <= 100, f"Value {value} should be in range [0, 100]"
    
    def test_string_types(self, fake):
        """Test string generation."""
        for _ in range(100):
            name = fake.name()
            assert isinstance(name, str), "Name should be string"
            assert len(name) > 0, "Name should not be empty"
    
    def test_datetime_types(self, fake):
        """Test datetime generation."""
        for _ in range(100):
            dt = fake.date_time_this_year()
            assert isinstance(dt, datetime), "Should be datetime object"
            assert dt.year == datetime.now().year, "Should be from this year"
    
    def test_float_types(self, fake):
        """Test float generation."""
        for _ in range(100):
            value = fake.pyfloat(min_value=0.0, max_value=100.0)
            assert isinstance(value, float), "Value should be float"
            assert 0.0 <= value <= 100.0, f"Value {value} should be in range [0.0, 100.0]"
    
    def test_decimal_types(self, fake):
        """Test decimal generation."""
        from decimal import Decimal
        
        for _ in range(100):
            value = fake.pydecimal(left_digits=3, right_digits=2, positive=True)
            assert isinstance(value, Decimal), "Value should be Decimal"
            assert value >= 0, "Value should be positive"


# ============================================================================
# CONSTRAINT TESTS
# ============================================================================

class TestConstraints:
    """Test constraint enforcement."""
    
    def test_not_null_constraint(self, fake):
        """Test NOT NULL constraint."""
        # Faker always generates non-null values by default
        for _ in range(100):
            name = fake.name()
            assert name is not None, "Name should not be None"
            assert len(name) > 0, "Name should not be empty"
    
    def test_range_constraints_int(self, fake):
        """Test integer range constraints."""
        for _ in range(100):
            age = fake.random_int(min=18, max=65)
            assert 18 <= age <= 65, f"Age {age} should be in range [18, 65]"
    
    def test_range_constraints_float(self, fake):
        """Test float range constraints."""
        for _ in range(100):
            score = fake.pyfloat(min_value=0.0, max_value=100.0)
            assert 0.0 <= score <= 100.0, f"Score {score} should be in range [0.0, 100.0]"
    
    def test_string_length_constraints(self, fake):
        """Test string length constraints."""
        for _ in range(100):
            text = fake.text(max_nb_chars=50)
            assert len(text) <= 50, f"Text length {len(text)} should be <= 50"
    
    def test_date_range_constraints(self, fake):
        """Test date range constraints."""
        for _ in range(100):
            dt = fake.date_time_this_month()
            now = datetime.now()
            assert dt.year == now.year, "Date should be from this year"
            assert dt.month == now.month, "Date should be from this month"


# ============================================================================
# DISTRIBUTION TESTS
# ============================================================================

class TestDistributions:
    """Test statistical distributions."""
    
    def test_uniform_distribution(self, fake):
        """Test uniform distribution of random integers."""
        values = [fake.random_int(min=0, max=100) for _ in range(1000)]
        
        mean = statistics.mean(values)
        
        # Mean should be around 50 for uniform distribution [0, 100]
        assert 45 < mean < 55, f"Mean {mean} should be close to 50"
    
    def test_data_variety(self, fake):
        """Test that generated data has variety."""
        names = [fake.name() for _ in range(100)]
        
        # Should have at least 90 unique names out of 100
        unique_names = len(set(names))
        assert unique_names >= 90, f"Should have high variety, got {unique_names} unique names"
    
    def test_email_format_validity(self, fake):
        """Test that all emails are valid format."""
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        for _ in range(100):
            email = fake.email()
            assert re.match(email_pattern, email), f"Email {email} should be valid format"
    
    def test_phone_number_generation(self, fake):
        """Test phone number generation."""
        for _ in range(100):
            phone = fake.phone_number()
            assert isinstance(phone, str), "Phone should be string"
            assert len(phone) > 5, "Phone should have reasonable length"


# ============================================================================
# DATA INTEGRITY TESTS
# ============================================================================

class TestDataIntegrity:
    """Test data integrity and consistency."""
    
    def test_consistent_seeding(self):
        """Test that seeding produces consistent results."""
        fake1 = Faker()
        Faker.seed(12345)
        result1 = [fake1.name() for _ in range(10)]
        
        fake2 = Faker()
        Faker.seed(12345)
        result2 = [fake2.name() for _ in range(10)]
        
        assert result1 == result2, "Same seed should produce same results"
    
    def test_different_locales(self):
        """Test generation with different locales."""
        fake_en = Faker('en_US')
        fake_fr = Faker('fr_FR')
        
        name_en = fake_en.name()
        name_fr = fake_fr.name()
        
        assert isinstance(name_en, str), "English name should be string"
        assert isinstance(name_fr, str), "French name should be string"
    
    def test_address_components(self, fake):
        """Test that address components are consistent."""
        for _ in range(50):
            address = fake.address()
            assert isinstance(address, str), "Address should be string"
            assert len(address) > 0, "Address should not be empty"
    
    def test_company_data(self, fake):
        """Test company data generation."""
        for _ in range(50):
            company = fake.company()
            assert isinstance(company, str), "Company should be string"
            assert len(company) > 0, "Company should not be empty"


# ============================================================================
# EDGE CASE TESTS
# ============================================================================

class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_minimum_values(self, fake):
        """Test generation at minimum boundary."""
        for _ in range(50):
            value = fake.random_int(min=0, max=0)
            assert value == 0, "Min=0, Max=0 should always give 0"
    
    def test_maximum_values(self, fake):
        """Test generation at maximum boundary."""
        for _ in range(50):
            value = fake.random_int(min=100, max=100)
            assert value == 100, "Min=100, Max=100 should always give 100"
    
    def test_large_text_generation(self, fake):
        """Test large text generation."""
        text = fake.text(max_nb_chars=5000)
        assert len(text) <= 5000, "Text should respect max length"
        assert len(text) > 0, "Text should not be empty"
    
    def test_empty_string_handling(self, fake):
        """Test that empty strings are not generated."""
        for _ in range(50):
            name = fake.name()
            assert name and name.strip(), "Name should not be empty or whitespace"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
