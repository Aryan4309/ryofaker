"""
Time-Series Generator
=====================

Generate time-series data with various patterns and characteristics.
"""

import math
import random
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union

import pandas as pd


class TimeSeriesGenerator:
    """
    Generate time-series data with various patterns.
    
    Patterns:
    - Linear trends (increasing/decreasing)
    - Exponential growth/decay
    - Periodic/cyclic patterns
    - Random walk
    - White noise
    - Seasonal patterns
    
    Example:
        >>> generator = TimeSeriesGenerator()
        >>> 
        >>> # Linear trend
        >>> ts = generator.generate(
        ...     start='2025-01-01',
        ...     periods=365,
        ...     freq='D',
        ...     pattern='linear',
        ...     slope=0.5,
        ... )
        >>> 
        >>> # Exponential growth
        >>> ts = generator.generate(
        ...     start='2025-01-01',
        ...     periods=100,
        ...     freq='H',
        ...     pattern='exponential',
        ...     growth_rate=0.05,
        ... )
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize time-series generator.
        
        Args:
            seed: Random seed for reproducibility
        """
        self.seed = seed
        if seed is not None:
            random.seed(seed)
    
    def generate(
        self,
        start: Union[str, datetime],
        periods: int,
        freq: str = 'D',
        pattern: str = 'linear',
        **kwargs: Any,
    ) -> pd.DataFrame:
        """
        Generate time-series data.
        
        Args:
            start: Start date/time
            periods: Number of data points
            freq: Frequency ('D'=day, 'H'=hour, 'T'=minute, 'S'=second)
            pattern: Pattern type ('linear', 'exponential', 'periodic', 'random_walk', 'noise')
            **kwargs: Pattern-specific parameters
        
        Returns:
            DataFrame with 'timestamp' and 'value' columns
        
        Example:
            >>> ts = generator.generate('2025-01-01', 365, 'D', 'linear', slope=1.0)
        """
        # Generate timestamps
        if isinstance(start, str):
            start = pd.to_datetime(start)
        
        timestamps = pd.date_range(start=start, periods=periods, freq=freq)
        
        # Generate values based on pattern
        if pattern == 'linear':
            values = self._generate_linear(periods, **kwargs)
        elif pattern == 'exponential':
            values = self._generate_exponential(periods, **kwargs)
        elif pattern == 'periodic':
            values = self._generate_periodic(periods, **kwargs)
        elif pattern == 'random_walk':
            values = self._generate_random_walk(periods, **kwargs)
        elif pattern == 'noise':
            values = self._generate_noise(periods, **kwargs)
        elif pattern == 'seasonal':
            values = self._generate_seasonal(periods, **kwargs)
        else:
            raise ValueError(f"Unknown pattern: {pattern}")
        
        return pd.DataFrame({
            'timestamp': timestamps,
            'value': values,
        })
    
    def _generate_linear(
        self,
        periods: int,
        slope: float = 1.0,
        intercept: float = 0.0,
        noise_std: float = 0.1,
    ) -> List[float]:
        """Generate linear trend: y = mx + b + noise."""
        values = []
        for i in range(periods):
            value = slope * i + intercept
            noise = random.gauss(0, noise_std)
            values.append(value + noise)
        return values
    
    def _generate_exponential(
        self,
        periods: int,
        initial_value: float = 1.0,
        growth_rate: float = 0.05,
        noise_std: float = 0.1,
    ) -> List[float]:
        """Generate exponential growth: y = a * e^(rt) + noise."""
        values = []
        for i in range(periods):
            value = initial_value * math.exp(growth_rate * i)
            noise = random.gauss(0, noise_std)
            values.append(value + noise)
        return values
    
    def _generate_periodic(
        self,
        periods: int,
        amplitude: float = 1.0,
        period: float = 24.0,
        phase: float = 0.0,
        offset: float = 0.0,
        noise_std: float = 0.1,
    ) -> List[float]:
        """Generate periodic pattern: y = A * sin(2π/T * x + φ) + C + noise."""
        values = []
        for i in range(periods):
            value = amplitude * math.sin(2 * math.pi / period * i + phase) + offset
            noise = random.gauss(0, noise_std)
            values.append(value + noise)
        return values
    
    def _generate_random_walk(
        self,
        periods: int,
        initial_value: float = 0.0,
        step_std: float = 1.0,
        drift: float = 0.0,
    ) -> List[float]:
        """Generate random walk: y_t = y_(t-1) + drift + noise."""
        values = [initial_value]
        for i in range(1, periods):
            step = random.gauss(drift, step_std)
            values.append(values[-1] + step)
        return values
    
    def _generate_noise(
        self,
        periods: int,
        mean: float = 0.0,
        std: float = 1.0,
    ) -> List[float]:
        """Generate white noise: y ~ N(μ, σ²)."""
        return [random.gauss(mean, std) for _ in range(periods)]
    
    def _generate_seasonal(
        self,
        periods: int,
        seasonal_period: int = 12,
        seasonal_amplitude: float = 1.0,
        trend_slope: float = 0.0,
        noise_std: float = 0.1,
    ) -> List[float]:
        """Generate data with seasonal pattern + trend."""
        values = []
        for i in range(periods):
            # Trend component
            trend = trend_slope * i
            
            # Seasonal component
            seasonal = seasonal_amplitude * math.sin(2 * math.pi * i / seasonal_period)
            
            # Noise
            noise = random.gauss(0, noise_std)
            
            values.append(trend + seasonal + noise)
        
        return values
    
    def generate_multi_variate(
        self,
        start: Union[str, datetime],
        periods: int,
        freq: str = 'D',
        columns: Dict[str, Dict[str, Any]] = None,
    ) -> pd.DataFrame:
        """
        Generate multi-variate time-series.
        
        Args:
            start: Start date/time
            periods: Number of periods
            freq: Frequency
            columns: Dict of column_name → {pattern, **params}
        
        Returns:
            DataFrame with timestamp and multiple value columns
        
        Example:
            >>> ts = generator.generate_multi_variate(
            ...     start='2025-01-01',
            ...     periods=365,
            ...     freq='D',
            ...     columns={
            ...         'temperature': {'pattern': 'seasonal', 'seasonal_period': 365},
            ...         'sales': {'pattern': 'linear', 'slope': 0.5},
            ...         'noise': {'pattern': 'noise'},
            ...     }
            ... )
        """
        if columns is None:
            columns = {'value': {'pattern': 'linear'}}
        
        # Generate timestamps
        if isinstance(start, str):
            start = pd.to_datetime(start)
        
        timestamps = pd.date_range(start=start, periods=periods, freq=freq)
        
        # Generate each column
        result = {'timestamp': timestamps}
        
        for col_name, col_config in columns.items():
            pattern = col_config.pop('pattern', 'linear')
            ts_data = self.generate(start, periods, freq, pattern, **col_config)
            result[col_name] = ts_data['value'].values
        
        return pd.DataFrame(result)
    
    def add_anomalies(
        self,
        ts_data: pd.DataFrame,
        num_anomalies: int = 5,
        anomaly_type: str = 'spike',
        magnitude: float = 3.0,
    ) -> pd.DataFrame:
        """
        Inject anomalies into time-series.
        
        Args:
            ts_data: Time-series DataFrame
            num_anomalies: Number of anomalies to inject
            anomaly_type: 'spike' or 'dip'
            magnitude: Anomaly magnitude (in std deviations)
        
        Returns:
            DataFrame with anomalies
        
        Example:
            >>> ts_clean = generator.generate('2025-01-01', 365, 'D', 'linear')
            >>> ts_anomalies = generator.add_anomalies(ts_clean, num_anomalies=10)
        """
        ts_copy = ts_data.copy()
        
        # Calculate statistics
        mean_val = ts_copy['value'].mean()
        std_val = ts_copy['value'].std()
        
        # Select random indices for anomalies
        num_rows = len(ts_copy)
        anomaly_indices = random.sample(range(num_rows), min(num_anomalies, num_rows))
        
        # Inject anomalies
        for idx in anomaly_indices:
            if anomaly_type == 'spike':
                ts_copy.loc[idx, 'value'] += magnitude * std_val
            elif anomaly_type == 'dip':
                ts_copy.loc[idx, 'value'] -= magnitude * std_val
        
        return ts_copy
    
    def add_missing_data(
        self,
        ts_data: pd.DataFrame,
        missing_rate: float = 0.1,
        missing_pattern: str = 'random',
    ) -> pd.DataFrame:
        """
        Inject missing values into time-series.
        
        Args:
            ts_data: Time-series DataFrame
            missing_rate: Percentage of missing values (0.0 to 1.0)
            missing_pattern: 'random' or 'clustered'
        
        Returns:
            DataFrame with missing values
        
        Example:
            >>> ts_complete = generator.generate('2025-01-01', 365, 'D', 'linear')
            >>> ts_missing = generator.add_missing_data(ts_complete, missing_rate=0.05)
        """
        ts_copy = ts_data.copy()
        num_rows = len(ts_copy)
        num_missing = int(num_rows * missing_rate)
        
        if missing_pattern == 'random':
            missing_indices = random.sample(range(num_rows), num_missing)
            ts_copy.loc[missing_indices, 'value'] = None
        
        elif missing_pattern == 'clustered':
            # Create missing value clusters
            cluster_size = 5
            num_clusters = num_missing // cluster_size
            
            for _ in range(num_clusters):
                start_idx = random.randint(0, num_rows - cluster_size)
                ts_copy.loc[start_idx:start_idx+cluster_size-1, 'value'] = None
        
        return ts_copy
    
    def __repr__(self) -> str:
        """String representation."""
        return "<TimeSeriesGenerator>"
