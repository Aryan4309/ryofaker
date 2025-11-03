"""
Banking Provider
================

Generate banking identifiers:
- Account numbers
- SWIFT/BIC codes
- Transaction IDs
- IBAN
"""

from faker.providers import BaseProvider


class Provider(BaseProvider):
    """
    Provider for banking identifiers.
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker()
        >>> print(rf.account_number())  # 1234567890123456
        >>> print(rf.swift_code())  # SBININBB123
        >>> print(rf.transaction_id())  # TXN20251016123456789
    """
    
    # Indian bank SWIFT code prefixes
    swift_prefixes = ['SBIN', 'HDFC', 'ICIC', 'AXIS', 'PUNB', 'UBIN', 'BARB', 'CNRB']
    
    def account_number(self, length: int = 16) -> str:
        """
        Generate bank account number.
        
        Args:
            length: Number of digits
        
        Returns:
            str: Account number
        
        Example:
            >>> rf.account_number()
            '1234567890123456'
        """
        return ''.join([str(self.random_digit()) for _ in range(length)])
    
    def swift_code(self, country: str = 'IN') -> str:
        """
        Generate SWIFT/BIC code.
        
        Format: AAAABBCCXXX
        - AAAA: Bank code
        - BB: Country code
        - CC: Location code
        - XXX: Branch code (optional)
        
        Args:
            country: Country code
        
        Returns:
            str: SWIFT code
        
        Example:
            >>> rf.swift_code()
            'SBININBB123'
        """
        bank_code = self.random_element(self.swift_prefixes)
        location = ''.join([self.random_element('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') for _ in range(2)])
        branch = ''.join([self.random_element('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') for _ in range(3)])
        
        return f"{bank_code}{country}{location}{branch}"
    
    def transaction_id(self) -> str:
        """
        Generate transaction ID.
        
        Returns:
            str: Transaction ID
        
        Example:
            >>> rf.transaction_id()
            'TXN20251016123456789'
        """
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d')
        sequence = self.random_int(100000000, 999999999)
        
        return f"TXN{timestamp}{sequence}"
    
    def iban(self, country: str = 'GB') -> str:
        """
        Generate IBAN (International Bank Account Number).
        
        Args:
            country: Country code
        
        Returns:
            str: IBAN
        
        Example:
            >>> rf.iban()
            'GB29NWBK60161331926819'
        """
        if country == 'GB':
            # UK: GB + 2 check digits + 4 bank code + 6 sort code + 8 account
            check = self.random_int(10, 99)
            bank = ''.join([self.random_element('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(4)])
            sort = self.random_int(100000, 999999)
            account = self.random_int(10000000, 99999999)
            
            return f"{country}{check}{bank}{sort}{account}"
        
        else:
            # Generic
            check = self.random_int(10, 99)
            rest = ''.join([str(self.random_digit()) for _ in range(18)])
            return f"{country}{check}{rest}"
    
    def routing_number(self) -> str:
        """
        Generate US routing number (ABA number).
        
        Returns:
            str: 9-digit routing number
        """
        # First 8 digits
        first_eight = ''.join([str(self.random_digit()) for _ in range(8)])
        
        # Calculate check digit
        digits = [int(d) for d in first_eight]
        check = (
            3 * (digits[0] + digits[3] + digits[6]) +
            7 * (digits[1] + digits[4] + digits[7]) +
            (digits[2] + digits[5])
        ) % 10
        
        return first_eight + str(check)
