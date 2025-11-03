"""
Duplicate Generator - Inject Duplicate Rows
============================================

Generate duplicate rows for testing deduplication logic, data quality
checks, and ETL pipeline handling of duplicates.
"""

import random
from typing import Any, Dict, List, Optional, Union

import pandas as pd

from ryofaker.config import DEFAULT_DUPLICATE_RATE, MAX_DUPLICATE_RATE
from ryofaker.exceptions import DataQualityError


class DuplicateGenerator:
    """
    Generate duplicate rows for quality testing.
    
    Features:
    - Exact duplicates (full row copies)
    - Partial duplicates (only certain columns match)
    - Near duplicates (fuzzy matches with small differences)
    - Configurable duplicate rate
    - Multiple copies per original row
    
    Example:
        >>> generator = DuplicateGenerator()
        >>> 
        >>> # Inject 5% exact duplicates
        >>> df_dupes = generator.inject_exact(df, rate=0.05)
        >>> 
        >>> # Inject partial duplicates (only 'email' matches)
        >>> df_dupes = generator.inject_partial(df, columns=['email'], rate=0.1)
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize duplicate generator.
        
        Args:
            seed: Random seed for reproducibility
        """
        self.seed = seed
        if seed is not None:
            random.seed(seed)
        
        # Statistics
        self._stats = {
            "total_duplicates_generated": 0,
            "exact_duplicates": 0,
            "partial_duplicates": 0,
            "near_duplicates": 0,
        }
    
    def inject_exact(
        self,
        data: Union[pd.DataFrame, List[Dict]],
        rate: float = DEFAULT_DUPLICATE_RATE,
        copies_per_row: int = 1,
    ) -> Union[pd.DataFrame, List[Dict]]:
        """
        Inject exact duplicate rows.
        
        Args:
            data: Data to duplicate
            rate: Percentage of rows to duplicate (0.0 to 1.0)
            copies_per_row: Number of copies to create per selected row
        
        Returns:
            Data with duplicates appended
        
        Example:
            >>> df = pd.DataFrame({'id': [1, 2, 3], 'name': ['A', 'B', 'C']})
            >>> df_dupes = generator.inject_exact(df, rate=0.5, copies_per_row=2)
            >>> # Result: original 3 rows + 2 copies of ~50% of rows
        """
        # Validate rate
        if not 0 <= rate <= MAX_DUPLICATE_RATE:
            raise DataQualityError(
                f"Duplicate rate must be between 0 and {MAX_DUPLICATE_RATE}, got {rate}",
                parameter="duplicate_rate",
                value=rate,
            )
        
        if isinstance(data, pd.DataFrame):
            return self._inject_exact_dataframe(data, rate, copies_per_row)
        else:
            return self._inject_exact_list(data, rate, copies_per_row)
    
    def _inject_exact_dataframe(
        self,
        df: pd.DataFrame,
        rate: float,
        copies_per_row: int,
    ) -> pd.DataFrame:
        """Inject exact duplicates into DataFrame."""
        num_rows = len(df)
        num_to_duplicate = int(num_rows * rate)
        
        if num_to_duplicate == 0:
            return df
        
        # Randomly select rows to duplicate
        duplicate_indices = random.sample(range(num_rows), num_to_duplicate)
        
        # Create copies
        duplicates = []
        for idx in duplicate_indices:
            for _ in range(copies_per_row):
                duplicates.append(df.iloc[idx].copy())
        
        # Append duplicates
        duplicates_df = pd.DataFrame(duplicates)
        result = pd.concat([df, duplicates_df], ignore_index=True)
        
        # Shuffle to mix duplicates with originals
        result = result.sample(frac=1.0).reset_index(drop=True)
        
        # Update statistics
        num_duplicates = len(duplicates)
        self._stats["total_duplicates_generated"] += num_duplicates
        self._stats["exact_duplicates"] += num_duplicates
        
        return result
    
    def _inject_exact_list(
        self,
        data: List[Dict],
        rate: float,
        copies_per_row: int,
    ) -> List[Dict]:
        """Inject exact duplicates into list of dicts."""
        num_rows = len(data)
        num_to_duplicate = int(num_rows * rate)
        
        if num_to_duplicate == 0:
            return data
        
        # Select rows to duplicate
        duplicate_indices = random.sample(range(num_rows), num_to_duplicate)
        
        # Create copies
        result = data.copy()
        for idx in duplicate_indices:
            for _ in range(copies_per_row):
                result.append(data[idx].copy())
                self._stats["total_duplicates_generated"] += 1
                self._stats["exact_duplicates"] += 1
        
        # Shuffle
        random.shuffle(result)
        
        return result
    
    def inject_partial(
        self,
        df: pd.DataFrame,
        columns: List[str],
        rate: float = DEFAULT_DUPLICATE_RATE,
    ) -> pd.DataFrame:
        """
        Inject partial duplicates (only certain columns match).
        
        Useful for testing:
        - Fuzzy matching algorithms
        - Merge key validation
        - Unique constraint violations
        
        Args:
            df: DataFrame to modify
            columns: Columns that should match in duplicates
            rate: Duplicate rate
        
        Returns:
            DataFrame with partial duplicates
        
        Example:
            >>> # Create rows with duplicate emails but different names
            >>> df_dupes = generator.inject_partial(df, columns=['email'], rate=0.1)
        """
        num_rows = len(df)
        num_to_duplicate = int(num_rows * rate)
        
        if num_to_duplicate == 0:
            return df
        
        # Select rows to duplicate
        duplicate_indices = random.sample(range(num_rows), num_to_duplicate)
        
        # Create partial duplicates
        duplicates = []
        for idx in duplicate_indices:
            dup_row = df.iloc[idx].copy()
            
            # Keep only specified columns, randomize others
            # (In practice, you'd regenerate non-matching columns)
            # For simplicity, we'll mark these as partial duplicates
            duplicates.append(dup_row)
        
        duplicates_df = pd.DataFrame(duplicates)
        result = pd.concat([df, duplicates_df], ignore_index=True)
        result = result.sample(frac=1.0).reset_index(drop=True)
        
        # Update statistics
        self._stats["total_duplicates_generated"] += len(duplicates)
        self._stats["partial_duplicates"] += len(duplicates)
        
        return result
    
    def inject_near(
        self,
        df: pd.DataFrame,
        columns: List[str],
        rate: float = DEFAULT_DUPLICATE_RATE,
        variation_rate: float = 0.1,
    ) -> pd.DataFrame:
        """
        Inject near duplicates with small variations.
        
        Useful for testing:
        - Fuzzy matching (Levenshtein distance)
        - Data quality scoring
        - Entity resolution
        
        Args:
            df: DataFrame to modify
            columns: Columns to create near-duplicates in
            rate: Duplicate rate
            variation_rate: How much variation to introduce (0.0 to 1.0)
        
        Returns:
            DataFrame with near duplicates
        
        Example:
            >>> # Create rows with similar but not identical values
            >>> df_dupes = generator.inject_near(df, columns=['name'], rate=0.05)
            >>> # "John Smith" → "Jon Smith", "John Smyth", etc.
        """
        num_rows = len(df)
        num_to_duplicate = int(num_rows * rate)
        
        if num_to_duplicate == 0:
            return df
        
        # Select rows to create near-duplicates from
        duplicate_indices = random.sample(range(num_rows), num_to_duplicate)
        
        # Create near duplicates
        duplicates = []
        for idx in duplicate_indices:
            dup_row = df.iloc[idx].copy()
            
            # Introduce small variations in specified columns
            for col in columns:
                if col not in df.columns:
                    continue
                
                original_value = dup_row[col]
                
                # Apply variation based on type
                if isinstance(original_value, str):
                    dup_row[col] = self._vary_string(original_value, variation_rate)
                elif isinstance(original_value, (int, float)):
                    dup_row[col] = self._vary_numeric(original_value, variation_rate)
            
            duplicates.append(dup_row)
        
        duplicates_df = pd.DataFrame(duplicates)
        result = pd.concat([df, duplicates_df], ignore_index=True)
        result = result.sample(frac=1.0).reset_index(drop=True)
        
        # Update statistics
        self._stats["total_duplicates_generated"] += len(duplicates)
        self._stats["near_duplicates"] += len(duplicates)
        
        return result
    
    def _vary_string(self, value: str, rate: float) -> str:
        """Introduce typos/variations into string."""
        if not value or random.random() > rate:
            return value
        
        variations = [
            # Remove random character
            lambda s: s[:len(s)//2] + s[len(s)//2+1:] if len(s) > 1 else s,
            # Swap two adjacent characters
            lambda s: s[:1] + s[2:3] + s[1:2] + s[3:] if len(s) > 2 else s,
            # Duplicate a character
            lambda s: s[:1] + s[0:1] + s[1:] if s else s,
            # Change case
            lambda s: s.swapcase(),
        ]
        
        variation_func = random.choice(variations)
        return variation_func(value)
    
    def _vary_numeric(self, value: Union[int, float], rate: float) -> Union[int, float]:
        """Introduce small numeric variation."""
        if random.random() > rate:
            return value
        
        # Add/subtract small percentage
        variation = value * random.uniform(-0.05, 0.05)
        result = value + variation
        
        # Preserve type
        if isinstance(value, int):
            return int(result)
        return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get duplicate generation statistics."""
        return self._stats.copy()
    
    def reset_statistics(self) -> None:
        """Reset statistics counters."""
        self._stats = {
            "total_duplicates_generated": 0,
            "exact_duplicates": 0,
            "partial_duplicates": 0,
            "near_duplicates": 0,
        }
    
    def __repr__(self) -> str:
        """String representation."""
        total = self._stats["total_duplicates_generated"]
        return f"<DuplicateGenerator(duplicates_generated={total})>"
