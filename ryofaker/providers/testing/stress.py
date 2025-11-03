"""
Stress Testing Provider
========================

Generate large data volumes for load testing:
- Large text blobs
- Deep JSON structures
- Wide tables (many columns)
- Binary data
"""

import json
import random
import string
from faker.providers import BaseProvider


class Provider(BaseProvider):
    """
    Provider for stress testing and load testing data.
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker()
        >>> 
        >>> # Large text
        >>> text = rf.large_text(size_mb=10)
        >>> 
        >>> # Deep JSON
        >>> data = rf.deep_json(depth=100)
        >>> 
        >>> # Wide table
        >>> row = rf.wide_row(num_columns=1000)
    """
    
    def large_text(self, size_mb: float = 1.0) -> str:
        """
        Generate large text blob.
        
        Args:
            size_mb: Target size in megabytes
        
        Returns:
            str: Large text string
        
        Example:
            >>> text = rf.large_text(size_mb=5)
            >>> assert len(text) >= 5 * 1024 * 1024
        """
        target_bytes = int(size_mb * 1024 * 1024)
        
        # Generate chunks of text
        chunk = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. " * 100
        num_chunks = target_bytes // len(chunk) + 1
        
        return (chunk * num_chunks)[:target_bytes]
    
    def large_binary(self, size_mb: float = 1.0) -> bytes:
        """
        Generate large binary blob.
        
        Args:
            size_mb: Target size in megabytes
        
        Returns:
            bytes: Large binary data
        
        Example:
            >>> data = rf.large_binary(size_mb=10)
        """
        target_bytes = int(size_mb * 1024 * 1024)
        return bytes([random.randint(0, 255) for _ in range(target_bytes)])
    
    def deep_json(self, depth: int = 50) -> dict:
        """
        Generate deeply nested JSON structure.
        
        Args:
            depth: Nesting depth
        
        Returns:
            dict: Deeply nested dictionary
        
        Example:
            >>> data = rf.deep_json(depth=100)
        """
        result = {"value": "leaf"}
        for i in range(depth):
            result = {f"level_{depth - i}": result}
        return result
    
    def wide_json(self, num_keys: int = 1000) -> dict:
        """
        Generate JSON with many keys.
        
        Args:
            num_keys: Number of top-level keys
        
        Returns:
            dict: Wide dictionary
        
        Example:
            >>> data = rf.wide_json(num_keys=10000)
        """
        return {f"key_{i}": f"value_{i}" for i in range(num_keys)}
    
    def complex_json(self, depth: int = 10, width: int = 10) -> dict:
        """
        Generate complex JSON with both depth and width.
        
        Args:
            depth: Nesting depth
            width: Number of children per level
        
        Returns:
            dict: Complex nested structure
        
        Example:
            >>> data = rf.complex_json(depth=5, width=5)
        """
        if depth == 0:
            return {"leaf": random.randint(0, 1000)}
        
        return {
            f"child_{i}": self.complex_json(depth - 1, width)
            for i in range(width)
        }
    
    def wide_row(self, num_columns: int = 100) -> dict:
        """
        Generate row with many columns.
        
        Args:
            num_columns: Number of columns
        
        Returns:
            dict: Row dictionary
        
        Example:
            >>> row = rf.wide_row(num_columns=1000)
        """
        return {
            f"col_{i}": self.generator.word() if i % 2 == 0 else self.random_int(0, 1000)
            for i in range(num_columns)
        }
    
    def large_array(self, size: int = 10000) -> list:
        """
        Generate large array.
        
        Args:
            size: Array length
        
        Returns:
            list: Large array
        
        Example:
            >>> arr = rf.large_array(size=100000)
        """
        return [self.random_int(0, 1000) for _ in range(size)]
    
    def repeated_pattern(self, pattern: str = "ABC", repetitions: int = 100000) -> str:
        """
        Generate string with repeated pattern.
        
        Args:
            pattern: Pattern to repeat
            repetitions: Number of repetitions
        
        Returns:
            str: Repeated pattern string
        
        Example:
            >>> text = rf.repeated_pattern("XYZ", 50000)
        """
        return pattern * repetitions
    
    def memory_intensive_object(self, size_mb: float = 100) -> dict:
        """
        Generate memory-intensive object for load testing.
        
        Args:
            size_mb: Target memory size
        
        Returns:
            dict: Large object
        
        Example:
            >>> obj = rf.memory_intensive_object(size_mb=500)
        """
        target_bytes = int(size_mb * 1024 * 1024)
        chunk_size = 1000
        num_chunks = target_bytes // chunk_size
        
        return {
            f"chunk_{i}": "X" * chunk_size
            for i in range(num_chunks)
        }
    
    def stress_dataset(self, rows: int = 10000, columns: int = 100) -> list:
        """
        Generate large dataset for stress testing.
        
        Args:
            rows: Number of rows
            columns: Number of columns
        
        Returns:
            list: Large dataset
        
        Example:
            >>> data = rf.stress_dataset(rows=100000, columns=50)
        """
        return [self.wide_row(columns) for _ in range(rows)]
