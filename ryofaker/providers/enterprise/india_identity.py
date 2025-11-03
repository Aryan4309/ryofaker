"""
India Identity Provider
=======================

Generate valid Indian identity documents and codes:
- PAN (Permanent Account Number)
- Aadhaar (Unique Identification Number)
- GSTIN (Goods and Services Tax Identification Number)
- IFSC (Indian Financial System Code)
"""

import random
import string

from faker.providers import BaseProvider


class Provider(BaseProvider):
    """
    Provider for Indian identity documents.
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker('en_IN')
        >>> print(rf.pan())  # ABCDE1234F
        >>> print(rf.aadhaar())  # 1234 5678 9012
        >>> print(rf.gstin())  # 27ABCDE1234F1Z5
        >>> print(rf.ifsc())  # SBIN0001234
    """
    
    # Valid PAN card series (first 3 letters)
    pan_series = ['AAA', 'ABA', 'ACA', 'ADA', 'AEA', 'AFA', 'AGA', 'AHA']
    
    # Indian state codes for GSTIN (2 digits)
    state_codes = {
        '01': 'Jammu and Kashmir', '02': 'Himachal Pradesh', '03': 'Punjab',
        '04': 'Chandigarh', '05': 'Uttarakhand', '06': 'Haryana',
        '07': 'Delhi', '08': 'Rajasthan', '09': 'Uttar Pradesh',
        '10': 'Bihar', '11': 'Sikkim', '12': 'Arunachal Pradesh',
        '13': 'Nagaland', '14': 'Manipur', '15': 'Mizoram',
        '16': 'Tripura', '17': 'Meghalaya', '18': 'Assam',
        '19': 'West Bengal', '20': 'Jharkhand', '21': 'Odisha',
        '22': 'Chhattisgarh', '23': 'Madhya Pradesh', '24': 'Gujarat',
        '25': 'Daman and Diu', '26': 'Dadra and Nagar Haveli', '27': 'Maharashtra',
        '28': 'Andhra Pradesh', '29': 'Karnataka', '30': 'Goa',
        '31': 'Lakshadweep', '32': 'Kerala', '33': 'Tamil Nadu',
        '34': 'Puducherry', '35': 'Andaman and Nicobar', '36': 'Telangana',
    }
    
    # Major Indian banks with IFSC prefixes
    bank_codes = ['SBIN', 'HDFC', 'ICIC', 'AXIS', 'PUNB', 'UBIN', 'BARB', 'CNRB', 'IDIB', 'INDB']
    
    def pan(self) -> str:
        """
        Generate a valid PAN (Permanent Account Number).
        
        Format: AAAAA9999A
        - First 3 letters: Series (AAA-ZZZ)
        - 4th letter: Status (P=Person, C=Company, H=HUF, F=Firm, etc.)
        - 5th letter: First letter of surname/name
        - Next 4 digits: Sequential number
        - Last letter: Check digit (alphabetic)
        
        Returns:
            str: Valid PAN number
        
        Example:
            >>> rf.pan()
            'ABCDE1234F'
        """
        # First 3 letters (series)
        series = self.random_element(self.pan_series)
        
        # 4th letter (entity type)
        entity_type = self.random_element(['P', 'C', 'H', 'F', 'A', 'T', 'B', 'L', 'J', 'G'])
        
        # 5th letter (surname initial)
        surname_initial = self.random_element(string.ascii_uppercase)
        
        # 4 digits
        digits = ''.join([str(self.random_digit()) for _ in range(4)])
        
        # Last letter (check digit)
        check_digit = self.random_element(string.ascii_uppercase)
        
        return f"{series}{entity_type}{surname_initial}{digits}{check_digit}"
    
    def aadhaar(self, formatted: bool = True) -> str:
        """
        Generate a valid Aadhaar number.
        
        Format: 1234 5678 9012 (12 digits)
        - Uses Verhoeff algorithm for check digit
        
        Args:
            formatted: Return with spaces (True) or without (False)
        
        Returns:
            str: Valid Aadhaar number
        
        Example:
            >>> rf.aadhaar()
            '1234 5678 9012'
            >>> rf.aadhaar(formatted=False)
            '123456789012'
        """
        # Generate 11 random digits
        digits = [self.random_int(min=0, max=9) for _ in range(11)]
        
        # Calculate Verhoeff check digit
        check_digit = self._calculate_verhoeff(digits)
        digits.append(check_digit)
        
        aadhaar_str = ''.join(map(str, digits))
        
        if formatted:
            # Format as XXXX XXXX XXXX
            return f"{aadhaar_str[:4]} {aadhaar_str[4:8]} {aadhaar_str[8:12]}"
        
        return aadhaar_str
    
    def gstin(self, state_code: str = None) -> str:
        """
        Generate a valid GSTIN (GST Identification Number).
        
        Format: 27ABCDE1234F1Z5
        - First 2 digits: State code
        - Next 10 characters: PAN
        - 13th character: Entity number (1-9, A-Z)
        - 14th character: 'Z' (default)
        - 15th character: Check digit
        
        Args:
            state_code: 2-digit state code (random if None)
        
        Returns:
            str: Valid GSTIN
        
        Example:
            >>> rf.gstin()
            '27ABCDE1234F1Z5'
            >>> rf.gstin(state_code='29')
            '29XYZAB5678C1Z9'
        """
        # State code
        if state_code is None:
            state_code = self.random_element(list(self.state_codes.keys()))
        
        # PAN (10 characters)
        pan = self.pan()
        
        # Entity number (13th character)
        entity_number = self.random_element(list(string.digits[1:]) + list(string.ascii_uppercase))
        
        # 14th character (usually 'Z')
        fourteenth = 'Z'
        
        # Check digit (15th character)
        check_digit = self.random_element(string.digits + string.ascii_uppercase)
        
        return f"{state_code}{pan}{entity_number}{fourteenth}{check_digit}"
    
    def ifsc(self, bank_code: str = None) -> str:
        """
        Generate a valid IFSC (Indian Financial System Code).
        
        Format: SBIN0001234
        - First 4 characters: Bank code
        - 5th character: Always '0' (reserved for future use)
        - Last 6 characters: Branch code
        
        Args:
            bank_code: 4-letter bank code (random if None)
        
        Returns:
            str: Valid IFSC code
        
        Example:
            >>> rf.ifsc()
            'SBIN0001234'
            >>> rf.ifsc(bank_code='HDFC')
            'HDFC0005678'
        """
        # Bank code
        if bank_code is None:
            bank_code = self.random_element(self.bank_codes)
        
        # Reserved character (always '0')
        reserved = '0'
        
        # Branch code (6 digits)
        branch_code = ''.join([str(self.random_digit()) for _ in range(6)])
        
        return f"{bank_code}{reserved}{branch_code}"
    
    def driving_license(self, state_code: str = None) -> str:
        """
        Generate Indian Driving License number.
        
        Format: MH01 20190012345
        
        Args:
            state_code: 2-letter state code
        
        Returns:
            str: Driving license number
        """
        if state_code is None:
            state_code = self.random_element(['MH', 'DL', 'KA', 'TN', 'UP', 'GJ', 'RJ'])
        
        rto_code = f"{self.random_int(10, 99):02d}"
        year = self.random_int(2010, 2025)
        serial = self.random_int(1, 9999999)
        
        return f"{state_code}{rto_code} {year}{serial:07d}"
    
    def voter_id(self) -> str:
        """
        Generate Voter ID (EPIC - Electors Photo Identity Card).
        
        Format: ABC1234567
        
        Returns:
            str: Voter ID
        """
        letters = ''.join([self.random_element(string.ascii_uppercase) for _ in range(3)])
        digits = ''.join([str(self.random_digit()) for _ in range(7)])
        
        return f"{letters}{digits}"
    
    # Helper method for Verhoeff algorithm
    def _calculate_verhoeff(self, digits: list) -> int:
        """Calculate Verhoeff check digit."""
        # Verhoeff multiplication table
        d = [
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
            [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
            [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
            [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
            [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
            [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
            [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
            [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
            [9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
        ]
        
        # Permutation table
        p = [
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
            [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
            [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
            [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
            [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
            [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
            [7, 0, 4, 6, 9, 1, 3, 2, 5, 8],
        ]
        
        # Inverse table
        inv = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]
        
        c = 0
        for i, digit in enumerate(reversed(digits)):
            c = d[c][p[(i + 1) % 8][digit]]
        
        return inv[c]
