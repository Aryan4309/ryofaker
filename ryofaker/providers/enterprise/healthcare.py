"""
Healthcare Provider
===================

Generate healthcare identifiers:
- MRN (Medical Record Number)
- Insurance IDs
- ICD-10 codes
- NPI (National Provider Identifier)
"""

from faker.providers import BaseProvider


class Provider(BaseProvider):
    """
    Provider for healthcare identifiers.
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker()
        >>> print(rf.mrn())  # MRN123456789
        >>> print(rf.insurance_id())  # INS-2025-0012345
        >>> print(rf.icd10_code())  # E11.9
    """
    
    # Common ICD-10 codes
    icd10_codes = [
        'E11.9',  # Type 2 diabetes mellitus without complications
        'I10',    # Essential (primary) hypertension
        'J45.9',  # Asthma, unspecified
        'M79.3',  # Panniculitis, unspecified
        'R51',    # Headache
        'F41.1',  # Generalized anxiety disorder
        'K21.9',  # Gastro-esophageal reflux disease
        'M25.50', # Pain in unspecified joint
        'J06.9',  # Acute upper respiratory infection
        'N39.0',  # Urinary tract infection
        'Z00.00', # Encounter for general adult medical examination
        'Z23',    # Encounter for immunization
        'I25.10', # Atherosclerotic heart disease
        'J44.0',  # Chronic obstructive pulmonary disease
        'N18.3',  # Chronic kidney disease, stage 3
    ]
    
    def mrn(self, prefix: str = 'MRN') -> str:
        """
        Generate Medical Record Number.
        
        Args:
            prefix: MRN prefix
        
        Returns:
            str: Medical record number
        
        Example:
            >>> rf.mrn()
            'MRN123456789'
        """
        number = self.random_int(100000000, 999999999)
        return f"{prefix}{number}"
    
    def insurance_id(self, provider: str = None) -> str:
        """
        Generate health insurance ID.
        
        Args:
            provider: Insurance provider name
        
        Returns:
            str: Insurance ID
        
        Example:
            >>> rf.insurance_id()
            'INS-2025-0012345'
        """
        if provider is None:
            provider = 'INS'
        
        year = self.random_int(2020, 2025)
        sequence = self.random_int(1, 9999999)
        
        return f"{provider}-{year}-{sequence:07d}"
    
    def icd10_code(self) -> str:
        """
        Generate ICD-10 diagnosis code.
        
        Returns:
            str: ICD-10 code
        
        Example:
            >>> rf.icd10_code()
            'E11.9'
        """
        return self.random_element(self.icd10_codes)
    
    def npi(self) -> str:
        """
        Generate NPI (National Provider Identifier) - US healthcare provider ID.
        
        Format: 10 digits with Luhn checksum
        
        Returns:
            str: NPI number
        
        Example:
            >>> rf.npi()
            '1234567893'
        """
        # First 9 digits
        first_nine = ''.join([str(self.random_digit()) for _ in range(9)])
        
        # Calculate Luhn check digit
        check_digit = self._calculate_luhn(first_nine)
        
        return first_nine + str(check_digit)
    
    def prescription_number(self) -> str:
        """
        Generate prescription number.
        
        Returns:
            str: Prescription number
        """
        return f"RX{self.random_int(100000, 999999)}"
    
    def patient_id(self) -> str:
        """
        Generate patient ID.
        
        Returns:
            str: Patient ID
        """
        return f"PT{self.random_int(10000000, 99999999)}"
    
    def _calculate_luhn(self, number: str) -> int:
        """Calculate Luhn check digit."""
        def luhn_sum(num_str):
            total = 0
            for i, digit in enumerate(reversed(num_str)):
                n = int(digit)
                if i % 2 == 0:
                    n *= 2
                    if n > 9:
                        n -= 9
                total += n
            return total
        
        check_sum = luhn_sum(number)
        return (10 - (check_sum % 10)) % 10
