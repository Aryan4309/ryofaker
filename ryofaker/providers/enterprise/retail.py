"""
Retail Provider
===============

Generate retail identifiers:
- SKU (Stock Keeping Unit)
- UPC (Universal Product Code)
- Order IDs
- Barcode numbers
"""

from faker.providers import BaseProvider


class Provider(BaseProvider):
    """
    Provider for retail identifiers.
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker()
        >>> print(rf.sku())  # SKU-ELEC-12345
        >>> print(rf.upc())  # 012345678905
        >>> print(rf.order_id())  # ORD-2025-0012345
    """
    
    # Product categories
    categories = ['ELEC', 'APPL', 'FURN', 'CLTH', 'BOOK', 'FOOD', 'TOY', 'HOME', 'SPRT']
    
    def sku(self, category: str = None) -> str:
        """
        Generate SKU (Stock Keeping Unit).
        
        Args:
            category: Product category code
        
        Returns:
            str: SKU
        
        Example:
            >>> rf.sku()
            'SKU-ELEC-12345'
        """
        if category is None:
            category = self.random_element(self.categories)
        
        number = self.random_int(10000, 99999)
        return f"SKU-{category}-{number}"
    
    def upc(self) -> str:
        """
        Generate UPC (Universal Product Code) with check digit.
        
        Format: 12 digits
        
        Returns:
            str: UPC barcode
        
        Example:
            >>> rf.upc()
            '012345678905'
        """
        # First 11 digits
        first_eleven = ''.join([str(self.random_digit()) for _ in range(11)])
        
        # Calculate check digit
        odd_sum = sum(int(first_eleven[i]) for i in range(0, 11, 2))
        even_sum = sum(int(first_eleven[i]) for i in range(1, 11, 2))
        
        check_digit = (10 - ((odd_sum * 3 + even_sum) % 10)) % 10
        
        return first_eleven + str(check_digit)
    
    def ean13(self) -> str:
        """
        Generate EAN-13 barcode.
        
        Returns:
            str: EAN-13 code
        """
        # First 12 digits
        first_twelve = ''.join([str(self.random_digit()) for _ in range(12)])
        
        # Calculate check digit
        odd_sum = sum(int(first_twelve[i]) for i in range(1, 12, 2))
        even_sum = sum(int(first_twelve[i]) for i in range(0, 12, 2))
        
        check_digit = (10 - ((odd_sum * 3 + even_sum) % 10)) % 10
        
        return first_twelve + str(check_digit)
    
    def order_id(self) -> str:
        """
        Generate order ID.
        
        Returns:
            str: Order ID
        
        Example:
            >>> rf.order_id()
            'ORD-2025-0012345'
        """
        year = self.random_int(2020, 2025)
        sequence = self.random_int(1, 9999999)
        
        return f"ORD-{year}-{sequence:07d}"
    
    def invoice_number(self) -> str:
        """
        Generate invoice number.
        
        Returns:
            str: Invoice number
        """
        return f"INV-{self.random_int(100000, 999999)}"
    
    def batch_number(self) -> str:
        """
        Generate product batch number.
        
        Returns:
            str: Batch number
        """
        year = self.random_int(20, 25)
        month = self.random_int(1, 12)
        sequence = self.random_int(1000, 9999)
        
        return f"BATCH{year}{month:02d}{sequence}"
