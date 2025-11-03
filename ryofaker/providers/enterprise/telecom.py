"""
Telecom Provider
================

Generate telecom identifiers:
- IMEI (International Mobile Equipment Identity) with Luhn checksum
- IMSI (International Mobile Subscriber Identity)
- MSISDN (Mobile Station International Subscriber Directory Number)
"""

from faker.providers import BaseProvider


class Provider(BaseProvider):
    """
    Provider for telecom identifiers.
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker()
        >>> print(rf.imei())  # 123456789012345
        >>> print(rf.imsi())  # 404011234567890
        >>> print(rf.msisdn())  # +91 98765 43210
    """
    
    # TAC (Type Allocation Code) - first 8 digits of IMEI
    # Real TAC codes from major manufacturers
    tac_codes = [
        '35328506',  # Apple iPhone
        '35699506',  # Samsung
        '86768903',  # Xiaomi
        '35875709',  # OnePlus
        '35404511',  # Oppo
        '86071004',  # Vivo
        '35891309',  # Motorola
        '35252505',  # Nokia
    ]
    
    # MCC (Mobile Country Code) - India
    mcc_india = ['404', '405']  # India country codes
    
    # MNC (Mobile Network Code) - Indian operators
    mnc_india = {
        '404': ['01', '02', '03', '04', '05', '07', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20', '21', '22', '24', '25', '27', '28', '29', '30', '31', '34', '36', '37', '38', '40', '41', '42', '43', '44', '45', '46', '49', '50', '51', '52', '53', '54', '55', '56', '57', '58', '60', '62', '64', '66', '67', '68', '69', '70', '71', '72', '73', '74', '75', '76', '77', '78', '79', '80', '81', '82', '83', '84', '85', '86', '87', '88', '89', '90', '91', '92', '93', '94', '95', '96', '97', '98'],
    }
    
    def imei(self, formatted: bool = False) -> str:
        """
        Generate valid IMEI with Luhn checksum.
        
        Format: 123456789012345 (15 digits)
        - TAC (8 digits): Type Allocation Code
        - SNR (6 digits): Serial Number
        - CD (1 digit): Check Digit (Luhn algorithm)
        
        Args:
            formatted: Return with dashes (True) or without (False)
        
        Returns:
            str: Valid IMEI number
        
        Example:
            >>> rf.imei()
            '123456789012345'
            >>> rf.imei(formatted=True)
            '12-345678-901234-5'
        """
        # TAC (8 digits)
        tac = self.random_element(self.tac_codes)
        
        # Serial Number (6 digits)
        snr = ''.join([str(self.random_digit()) for _ in range(6)])
        
        # Calculate Luhn check digit
        imei_without_cd = tac + snr
        check_digit = self._calculate_luhn(imei_without_cd)
        
        imei = imei_without_cd + str(check_digit)
        
        if formatted:
            # Format as XX-XXXXXX-XXXXXX-X
            return f"{imei[:2]}-{imei[2:8]}-{imei[8:14]}-{imei[14]}"
        
        return imei
    
    def imsi(self, country: str = 'IN') -> str:
        """
        Generate IMSI (International Mobile Subscriber Identity).
        
        Format: 404011234567890 (15 digits)
        - MCC (3 digits): Mobile Country Code
        - MNC (2-3 digits): Mobile Network Code
        - MSIN (9-10 digits): Mobile Subscription Identification Number
        
        Args:
            country: Country code ('IN' for India, 'US', 'GB', etc.)
        
        Returns:
            str: IMSI number
        
        Example:
            >>> rf.imsi()
            '404011234567890'
        """
        # MCC based on country
        if country == 'IN':
            mcc = self.random_element(self.mcc_india)
            mnc = self.random_element(self.mnc_india.get(mcc, ['01']))
        else:
            # Generic
            mcc = str(self.random_int(100, 999))
            mnc = str(self.random_int(10, 99))
        
        # MSIN (remaining digits to make 15 total)
        msin_length = 15 - len(mcc) - len(mnc)
        msin = ''.join([str(self.random_digit()) for _ in range(msin_length)])
        
        return f"{mcc}{mnc}{msin}"
    
    def msisdn(self, country_code: str = '+91', formatted: bool = True) -> str:
        """
        Generate MSISDN (mobile phone number).
        
        Args:
            country_code: Country code (default: '+91' for India)
            formatted: Return formatted with spaces
        
        Returns:
            str: Mobile phone number
        
        Example:
            >>> rf.msisdn()
            '+91 98765 43210'
            >>> rf.msisdn(country_code='+1')
            '+1 555 123 4567'
        """
        if country_code == '+91':
            # Indian mobile: +91 XXXXX XXXXX (10 digits)
            # Starts with 6, 7, 8, or 9
            first_digit = self.random_element(['6', '7', '8', '9'])
            rest = ''.join([str(self.random_digit()) for _ in range(9)])
            
            number = first_digit + rest
            
            if formatted:
                return f"{country_code} {number[:5]} {number[5:]}"
            return f"{country_code}{number}"
        
        elif country_code == '+1':
            # US/Canada: +1 XXX XXX XXXX
            area_code = str(self.random_int(200, 999))
            exchange = str(self.random_int(200, 999))
            subscriber = str(self.random_int(1000, 9999))
            
            if formatted:
                return f"{country_code} {area_code} {exchange} {subscriber}"
            return f"{country_code}{area_code}{exchange}{subscriber}"
        
        else:
            # Generic
            number = ''.join([str(self.random_digit()) for _ in range(10)])
            if formatted:
                return f"{country_code} {number[:5]} {number[5:]}"
            return f"{country_code}{number}"
    
    def iccid(self) -> str:
        """
        Generate ICCID (Integrated Circuit Card Identifier) for SIM cards.
        
        Format: 89910123456789012345 (19-20 digits)
        
        Returns:
            str: ICCID number
        """
        # Major Industry Identifier (89 for telecom)
        mii = '89'
        
        # Country code
        country = str(self.random_int(10, 99))
        
        # Issuer identifier
        issuer = ''.join([str(self.random_digit()) for _ in range(2)])
        
        # Account identification
        account = ''.join([str(self.random_digit()) for _ in range(12)])
        
        # Check digit (Luhn)
        iccid_without_cd = mii + country + issuer + account
        check_digit = self._calculate_luhn(iccid_without_cd)
        
        return iccid_without_cd + str(check_digit)
    
    def _calculate_luhn(self, number: str) -> int:
        """
        Calculate Luhn check digit.
        
        Args:
            number: Number string without check digit
        
        Returns:
            int: Check digit (0-9)
        """
        def luhn_sum(num_str):
            total = 0
            for i, digit in enumerate(reversed(num_str)):
                n = int(digit)
                if i % 2 == 0:  # Every other digit from right
                    n *= 2
                    if n > 9:
                        n -= 9
                total += n
            return total
        
        check_sum = luhn_sum(number)
        return (10 - (check_sum % 10)) % 10
