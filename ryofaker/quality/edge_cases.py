"""
Edge Case Generator - Boundary Values
======================================

Generate edge cases and boundary values for testing.
"""

import string
from typing import List, Optional


class EdgeCaseGenerator:
    """
    Generate edge case and boundary values for testing.
    
    Categories:
    - String boundaries (empty, max length, special chars)
    - Numeric boundaries (min, max, zero, negative)
    - Date boundaries (epoch, year 2038, leap years)
    - Security test cases (SQL injection, XSS)
    - Unicode edge cases (emoji, RTL text)
    
    Example:
        >>> generator = EdgeCaseGenerator()
        >>> 
        >>> # Max length varchar
        >>> max_string = generator.max_varchar(255)
        >>> 
        >>> # SQL injection test string
        >>> sql_injection = generator.sql_injection()
        >>> 
        >>> # Unicode edge cases
        >>> emoji_text = generator.unicode_emoji()
    """
    
    def __init__(self):
        """Initialize edge case generator."""
        pass
    
    # -------------------------------------------------------------------------
    # String Edge Cases
    # -------------------------------------------------------------------------
    
    def max_varchar(self, length: int = 255) -> str:
        """
        Generate string of exactly specified length.
        
        Args:
            length: Target length
        
        Returns:
            str: String of exact length
        
        Example:
            >>> text = generator.max_varchar(255)
            >>> assert len(text) == 255
        """
        return "A" * length
    
    def empty_string(self) -> str:
        """Return empty string."""
        return ""
    
    def whitespace_string(self, length: int = 10) -> str:
        """Return string of only whitespace."""
        return " " * length
    
    def special_characters(self) -> str:
        """Return string with special characters."""
        return "!@#$%^&*()_+-=[]{}|;:',.<>?/~`"
    
    def unicode_emoji(self) -> str:
        """Return string with emoji."""
        return "🚀💯😊🎉✨🔥💪👍🌟💖"
    
    def unicode_rtl(self) -> str:
        """Return right-to-left text (Arabic/Hebrew)."""
        return "مرحبا שלום"
    
    def unicode_mixed(self) -> str:
        """Return mixed scripts (Latin, Cyrillic, Arabic, Chinese)."""
        return "Hello Привет مرحبا 你好"
    
    def control_characters(self) -> str:
        """Return string with control characters."""
        return "\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\x0c\r"
    
    def long_word(self, length: int = 100) -> str:
        """Return single word of specified length (no spaces)."""
        return "a" * length
    
    # -------------------------------------------------------------------------
    # Numeric Edge Cases
    # -------------------------------------------------------------------------
    
    def max_int32(self) -> int:
        """Return maximum 32-bit signed integer."""
        return 2147483647
    
    def min_int32(self) -> int:
        """Return minimum 32-bit signed integer."""
        return -2147483648
    
    def max_int64(self) -> int:
        """Return maximum 64-bit signed integer."""
        return 9223372036854775807
    
    def min_int64(self) -> int:
        """Return minimum 64-bit signed integer."""
        return -9223372036854775808
    
    def zero(self) -> int:
        """Return zero."""
        return 0
    
    def negative_one(self) -> int:
        """Return -1."""
        return -1
    
    def float_infinity(self) -> float:
        """Return positive infinity."""
        return float('inf')
    
    def float_negative_infinity(self) -> float:
        """Return negative infinity."""
        return float('-inf')
    
    def float_nan(self) -> float:
        """Return NaN (Not a Number)."""
        return float('nan')
    
    # -------------------------------------------------------------------------
    # Security Test Cases
    # -------------------------------------------------------------------------
    
    def sql_injection(self) -> str:
        """
        Return SQL injection test string.
        
        Returns:
            str: SQL injection payload
        
        Example:
            >>> payload = generator.sql_injection()
            >>> # Test if application sanitizes: "'; DROP TABLE users; --"
        """
        return "'; DROP TABLE users; --"
    
    def sql_injection_advanced(self) -> List[str]:
        """Return list of advanced SQL injection payloads."""
        return [
            "' OR '1'='1",
            "' OR '1'='1' --",
            "' OR '1'='1' /*",
            "admin'--",
            "admin' #",
            "admin'/*",
            "' OR 1=1--",
            "') OR ('1'='1",
            "1' UNION SELECT NULL--",
            "' WAITFOR DELAY '00:00:05'--",
        ]
    
    def xss_payload(self) -> str:
        """
        Return XSS (Cross-Site Scripting) test string.
        
        Returns:
            str: XSS payload
        
        Example:
            >>> payload = generator.xss_payload()
            >>> # Test if application escapes: <script>alert('XSS')</script>
        """
        return "<script>alert('XSS')</script>"
    
    def xss_advanced(self) -> List[str]:
        """Return list of XSS payloads."""
        return [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "<svg onload=alert('XSS')>",
            "javascript:alert('XSS')",
            "<iframe src='javascript:alert(\"XSS\")'></iframe>",
            "<body onload=alert('XSS')>",
        ]
    
    def path_traversal(self) -> str:
        """Return path traversal test string."""
        return "../../../etc/passwd"
    
    def command_injection(self) -> str:
        """Return command injection test string."""
        return "; cat /etc/passwd"
    
    def xml_bomb(self) -> str:
        """Return XML bomb payload (billion laughs attack)."""
        return """<?xml version="1.0"?>
<!DOCTYPE lolz [
  <!ENTITY lol "lol">
  <!ENTITY lol2 "&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;">
]>
<lolz>&lol2;</lolz>"""
    
    # -------------------------------------------------------------------------
    # Format Edge Cases
    # -------------------------------------------------------------------------
    
    def invalid_email(self) -> str:
        """Return invalid email format."""
        return "not-an-email"
    
    def invalid_url(self) -> str:
        """Return invalid URL format."""
        return "ht!tp://invalid url .com"
    
    def invalid_phone(self) -> str:
        """Return invalid phone number format."""
        return "123-ABC-DEFG"
    
    def invalid_date(self) -> str:
        """Return invalid date string."""
        return "2025-13-45"  # Month 13, day 45
    
    def invalid_json(self) -> str:
        """Return malformed JSON."""
        return '{"key": "value", "incomplete":'
    
    # -------------------------------------------------------------------------
    # Batch Generators
    # -------------------------------------------------------------------------
    
    def all_sql_injections(self) -> List[str]:
        """Get all SQL injection test cases."""
        basic = [self.sql_injection()]
        advanced = self.sql_injection_advanced()
        return basic + advanced
    
    def all_xss_payloads(self) -> List[str]:
        """Get all XSS test cases."""
        basic = [self.xss_payload()]
        advanced = self.xss_advanced()
        return basic + advanced
    
    def all_string_edge_cases(self) -> List[str]:
        """Get all string edge cases."""
        return [
            self.empty_string(),
            self.whitespace_string(),
            self.special_characters(),
            self.unicode_emoji(),
            self.unicode_rtl(),
            self.unicode_mixed(),
            self.control_characters(),
            self.max_varchar(255),
            self.max_varchar(65535),
        ]
    
    def all_numeric_edge_cases(self) -> List[int]:
        """Get all numeric edge cases."""
        return [
            self.zero(),
            self.negative_one(),
            self.max_int32(),
            self.min_int32(),
            self.max_int64(),
            self.min_int64(),
        ]
    
    def __repr__(self) -> str:
        """String representation."""
        return "<EdgeCaseGenerator>"
