"""
E-commerce Provider
===================

Generate e-commerce identifiers:
- Cart IDs
- Product codes
- Coupon codes
- Session IDs
"""

import random
import string

from faker.providers import BaseProvider


class Provider(BaseProvider):
    """
    Provider for e-commerce identifiers.
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker()
        >>> print(rf.cart_id())  # CART-1A2B3C4D
        >>> print(rf.product_code())  # PROD-ELEC-12345
        >>> print(rf.coupon_code())  # SAVE20OFF
    """
    
    def cart_id(self) -> str:
        """
        Generate shopping cart ID.
        
        Returns:
            str: Cart ID
        
        Example:
            >>> rf.cart_id()
            'CART-1A2B3C4D'
        """
        suffix = ''.join([self.random_element(string.ascii_uppercase + string.digits) for _ in range(8)])
        return f"CART-{suffix}"
    
    def product_code(self, category: str = None) -> str:
        """
        Generate product code.
        
        Args:
            category: Product category
        
        Returns:
            str: Product code
        
        Example:
            >>> rf.product_code()
            'PROD-ELEC-12345'
        """
        if category is None:
            category = self.random_element(['ELEC', 'FASH', 'HOME', 'BOOK', 'FOOD'])
        
        number = self.random_int(10000, 99999)
        return f"PROD-{category}-{number}"
    
    def coupon_code(self, length: int = 8) -> str:
        """
        Generate coupon/promo code.
        
        Args:
            length: Code length
        
        Returns:
            str: Coupon code
        
        Example:
            >>> rf.coupon_code()
            'SAVE20OFF'
        """
        code = ''.join([self.random_element(string.ascii_uppercase + string.digits) for _ in range(length)])
        return code
    
    def session_id(self) -> str:
        """
        Generate session ID.
        
        Returns:
            str: Session ID
        """
        return ''.join([self.random_element(string.ascii_lowercase + string.digits) for _ in range(32)])
    
    def tracking_number(self, carrier: str = 'FEDEX') -> str:
        """
        Generate shipping tracking number.
        
        Args:
            carrier: Shipping carrier
        
        Returns:
            str: Tracking number
        """
        if carrier == 'FEDEX':
            return ''.join([str(self.random_digit()) for _ in range(12)])
        elif carrier == 'UPS':
            return '1Z' + ''.join([self.random_element(string.ascii_uppercase + string.digits) for _ in range(16)])
        elif carrier == 'USPS':
            return ''.join([str(self.random_digit()) for _ in range(20)])
        else:
            return ''.join([str(self.random_digit()) for _ in range(16)])
    
    def wishlist_id(self) -> str:
        """
        Generate wishlist ID.
        
        Returns:
            str: Wishlist ID
        """
        return f"WL-{self.random_int(100000, 999999)}"
