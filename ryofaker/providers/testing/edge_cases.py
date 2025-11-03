"""
Edge Case Provider
==================

Generate edge cases and boundary values for testing:
- Maximum length strings
- Special characters and unicode
- SQL injection strings
- XSS payloads
- NULL bytes and control characters
- Boundary numeric values
"""

import string
from faker.providers import BaseProvider


class Provider(BaseProvider):
    """
    Provider for edge cases and boundary values.
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker()
        >>> 
        >>> # String edge cases
        >>> print(rf.max_varchar(255))
        >>> print(rf.unicode_emoji())
        >>> print(rf.null_byte_string())
        >>> 
        >>> # Security test cases
        >>> print(rf.sql_injection())
        >>> print(rf.xss_payload())
        >>> 
        >>> # Numeric boundaries
        >>> print(rf.max_int32())
        >>> print(rf.min_int64())
    """
    
    # -------------------------------------------------------------------------
    # String Edge Cases
    # -------------------------------------------------------------------------
    
    def max_varchar(self, length: int = 255) -> str:
        """
        Generate string of exactly specified length.
        
        Args:
            length: Target string length
        
        Returns:
            str: String of exact length
        
        Example:
            >>> text = rf.max_varchar(255)
            >>> assert len(text) == 255
        """
        return "A" * length
    
    def max_varchar_unicode(self, length: int = 255) -> str:
        """
        Generate max length string with unicode characters.
        
        Args:
            length: Target length
        
        Returns:
            str: Unicode string of exact length
        """
        # Mix of different unicode ranges
        chars = "ABCDαβγδ中文日本語한국어🚀💯😊" * (length // 10 + 1)
        return chars[:length]
    
    def empty_string(self) -> str:
        """Return empty string."""
        return ""
    
    def whitespace_only(self, length: int = 10) -> str:
        """
        Generate string with only whitespace.
        
        Args:
            length: Number of spaces
        
        Returns:
            str: Whitespace string
        """
        return " " * length
    
    def leading_trailing_spaces(self, text: str = "data") -> str:
        """
        Add leading and trailing spaces to text.
        
        Args:
            text: Base text
        
        Returns:
            str: Text with spaces
        """
        return f"   {text}   "
    
    def special_characters(self) -> str:
        """Return string with all special characters."""
        return "!@#$%^&*()_+-=[]{}|;:',.<>?/~`\\"
    
    def unicode_emoji(self) -> str:
        """Return string with various emoji."""
        return "🚀💯😊🎉✨🔥💪👍🌟💖❤️👏🙌🤔😂🤣😍😎🥳"
    
    def unicode_rtl(self) -> str:
        """Return right-to-left text (Arabic/Hebrew)."""
        return "مرحبا بك في العالم العربي שלום לכולם"
    
    def unicode_mixed_scripts(self) -> str:
        """Return mixed unicode scripts."""
        return "Hello Привет مرحبا 你好 こんにちは 안녕하세요 नमस्ते"
    
    def unicode_combining_marks(self) -> str:
        """Return text with combining diacritical marks."""
        return "Héllö Wörld with ̃ ̀ ́ ̂ ̄ combining marks"
    
    def unicode_zero_width(self) -> str:
        """Return text with zero-width characters."""
        return "Hello\u200BWorld\u200C\u200D\uFEFF"
    
    def control_characters(self) -> str:
        """Return string with control characters."""
        return "\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\x0c\r\x0e\x0f"
    
    def null_byte_string(self) -> str:
        """Return string with NULL bytes."""
        return "Hello\x00World\x00Test"
    
    def newline_variations(self) -> str:
        """Return text with different newline types."""
        return "Line1\nLine2\rLine3\r\nLine4"
    
    def long_word(self, length: int = 1000) -> str:
        """
        Generate single very long word (no spaces).
        
        Args:
            length: Word length
        
        Returns:
            str: Long word
        """
        return "a" * length
    
    def repeated_character(self, char: str = "x", count: int = 10000) -> str:
        """
        Generate string with repeated character.
        
        Args:
            char: Character to repeat
            count: Repetition count
        
        Returns:
            str: Repeated string
        """
        return char * count
    
    # -------------------------------------------------------------------------
    # Security Test Cases
    # -------------------------------------------------------------------------
    
    def sql_injection(self) -> str:
        """
        Return SQL injection test string.
        
        Returns:
            str: SQL injection payload
        """
        payloads = [
            "'; DROP TABLE users; --",
            "' OR '1'='1",
            "' OR '1'='1' --",
            "' OR 1=1--",
            "admin'--",
            "' UNION SELECT NULL--",
            "1' AND 1=1--",
            "' WAITFOR DELAY '00:00:05'--",
        ]
        return self.random_element(payloads)
    
    def sql_injection_advanced(self) -> list:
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
            "1' UNION SELECT NULL, NULL, NULL--",
            "' WAITFOR DELAY '00:00:05'--",
            "1' AND 1=(SELECT COUNT(*) FROM users)--",
            "' OR 'a'='a",
            "' OR username LIKE '%admin%",
            "1'; EXEC sp_MSForEachTable 'DROP TABLE ?'--",
        ]
    
    def xss_payload(self) -> str:
        """
        Return XSS (Cross-Site Scripting) test string.
        
        Returns:
            str: XSS payload
        """
        payloads = [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "<svg onload=alert('XSS')>",
            "javascript:alert('XSS')",
            "<iframe src='javascript:alert(\"XSS\")'></iframe>",
            "<body onload=alert('XSS')>",
        ]
        return self.random_element(payloads)
    
    def xss_advanced(self) -> list:
        """Return list of XSS payloads."""
        return [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "<svg onload=alert('XSS')>",
            "javascript:alert('XSS')",
            "<iframe src='javascript:alert(\"XSS\")'></iframe>",
            "<body onload=alert('XSS')>",
            "<input onfocus=alert('XSS') autofocus>",
            "<select onfocus=alert('XSS') autofocus>",
            "<textarea onfocus=alert('XSS') autofocus>",
            "<keygen onfocus=alert('XSS') autofocus>",
            "<video><source onerror=alert('XSS')>",
            "<audio src=x onerror=alert('XSS')>",
            "<details open ontoggle=alert('XSS')>",
        ]
    
    def path_traversal(self) -> str:
        """Return path traversal test string."""
        return "../../../etc/passwd"
    
    def command_injection(self) -> str:
        """Return command injection test string."""
        payloads = [
            "; cat /etc/passwd",
            "| cat /etc/passwd",
            "& cat /etc/passwd",
            "`cat /etc/passwd`",
            "$(cat /etc/passwd)",
        ]
        return self.random_element(payloads)
    
    def ldap_injection(self) -> str:
        """Return LDAP injection test string."""
        return "*)(uid=*))(|(uid=*"
    
    def xml_bomb(self) -> str:
        """Return XML bomb payload (billion laughs attack)."""
        return """<?xml version="1.0"?>
<!DOCTYPE lolz [
  <!ENTITY lol "lol">
  <!ENTITY lol2 "&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;">
  <!ENTITY lol3 "&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;">
]>
<lolz>&lol3;</lolz>"""
    
    def xxe_payload(self) -> str:
        """Return XXE (XML External Entity) injection payload."""
        return """<?xml version="1.0"?>
<!DOCTYPE foo [
  <!ELEMENT foo ANY >
  <!ENTITY xxe SYSTEM "file:///etc/passwd" >]>
<foo>&xxe;</foo>"""
    
    # -------------------------------------------------------------------------
    # Format Edge Cases
    # -------------------------------------------------------------------------
    
    def invalid_email(self) -> str:
        """Return invalid email format."""
        invalid_emails = [
            "not-an-email",
            "@example.com",
            "user@",
            "user name@example.com",
            "user@.com",
            "user@example",
        ]
        return self.random_element(invalid_emails)
    
    def invalid_url(self) -> str:
        """Return invalid URL format."""
        return "ht!tp://invalid url .com"
    
    def invalid_phone(self) -> str:
        """Return invalid phone number."""
        return "123-ABC-DEFG"
    
    def invalid_date(self) -> str:
        """Return invalid date string."""
        return "2025-13-45"  # Invalid month and day
    
    def invalid_json(self) -> str:
        """Return malformed JSON."""
        return '{"key": "value", "incomplete":'
    
    def invalid_xml(self) -> str:
        """Return malformed XML."""
        return "<root><unclosed>"
    
    # -------------------------------------------------------------------------
    # Numeric Edge Cases
    # -------------------------------------------------------------------------
    
    def max_int8(self) -> int:
        """Return maximum 8-bit signed integer."""
        return 127
    
    def min_int8(self) -> int:
        """Return minimum 8-bit signed integer."""
        return -128
    
    def max_int16(self) -> int:
        """Return maximum 16-bit signed integer."""
        return 32767
    
    def min_int16(self) -> int:
        """Return minimum 16-bit signed integer."""
        return -32768
    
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
    
    def negative_zero(self) -> float:
        """Return negative zero."""
        return -0.0
    
    def float_infinity(self) -> float:
        """Return positive infinity."""
        return float('inf')
    
    def float_negative_infinity(self) -> float:
        """Return negative infinity."""
        return float('-inf')
    
    def float_nan(self) -> float:
        """Return NaN (Not a Number)."""
        return float('nan')
    
    def float_epsilon(self) -> float:
        """Return smallest positive float."""
        import sys
        return sys.float_info.epsilon
    
    # -------------------------------------------------------------------------
    # Batch Generators
    # -------------------------------------------------------------------------
    
    def all_sql_injections(self) -> list:
        """Get all SQL injection test cases."""
        basic = [self.sql_injection()]
        advanced = self.sql_injection_advanced()
        return basic + advanced
    
    def all_xss_payloads(self) -> list:
        """Get all XSS test cases."""
        basic = [self.xss_payload()]
        advanced = self.xss_advanced()
        return basic + advanced
    
    def all_string_edge_cases(self) -> list:
        """Get all string edge cases."""
        return [
            self.empty_string(),
            self.whitespace_only(),
            self.special_characters(),
            self.unicode_emoji(),
            self.unicode_rtl(),
            self.unicode_mixed_scripts(),
            self.control_characters(),
            self.null_byte_string(),
            self.max_varchar(255),
            self.max_varchar(65535),
        ]
    
    def all_numeric_edge_cases(self) -> list:
        """Get all numeric edge cases."""
        return [
            self.zero(),
            self.max_int32(),
            self.min_int32(),
            self.max_int64(),
            self.min_int64(),
            self.float_infinity(),
            self.float_negative_infinity(),
            self.float_nan(),
        ]