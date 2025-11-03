"""
Seasonality Generator
=====================

Generate data with seasonal patterns for testing seasonal models,
forecasting algorithms, and time-series analysis.
"""

import math
import random
from typing import Any, Dict, List, Optional

import pandas as pd


class SeasonalityGenerator:
    """
    Generate seasonal patterns.
    
    Seasonal Types:
    - Daily (24-hour cycles)
    - Weekly (7-day cycles)
    - Monthly (30-day cycles)
    - Quarterly (90-day cycles)
    - Yearly (365-day cycles)
    
    Example:
        >>> generator = SeasonalityGenerator()
        >>> 
        >>> # Weekly sales pattern (high on weekends)
        >>> pattern = generator.weekly(
        ...     periods=365,
        ...     peak_day=6,  # Sunday
        ...     amplitude=1000,
        ... )
        >>> 
        >>> # Yearly temperature pattern
        >>> pattern = generator.yearly(
        ...     periods=365,
        ...     peak_day=180,  # Mid-summer
        ...     amplitude=20,
        ... )
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize seasonality generator.
        
        Args:
            seed: Random seed
        """
        self.seed = seed
        if seed is not None:
            random.seed(seed)
    
    def daily(
        self,
        periods: int,
        peak_hour: int = 12,
        amplitude: float = 1.0,
        baseline: float = 0.0,
        noise_std: float = 0.1,
    ) -> List[float]:
        """
        Generate daily seasonal pattern (24-hour cycle).
        
        Args:
            periods: Number of data points
            peak_hour: Hour of peak (0-23)
            amplitude: Pattern amplitude
            baseline: Baseline value
            noise_std: Noise standard deviation
        
        Returns:
            list: Seasonal values
        
        Example:
            >>> # Website traffic with peak at 2 PM
            >>> traffic = generator.daily(periods=168, peak_hour=14, amplitude=1000)
        """
        values = []
        period_length = 24  # Hours in a day
        
        for i in range(periods):
            # Calculate position in cycle
            phase = (i % period_length) / period_length * 2 * math.pi
            
            # Shift to peak at desired hour
            peak_phase = (peak_hour / period_length) * 2 * math.pi
            
            # Sinusoidal pattern
            value = amplitude * math.sin(phase - peak_phase + math.pi/2) + baseline
            
            # Add noise
            noise = random.gauss(0, noise_std * amplitude)
            values.append(value + noise)
        
        return values
    
    def weekly(
        self,
        periods: int,
        peak_day: int = 6,  # 0=Monday, 6=Sunday
        amplitude: float = 1.0,
        baseline: float = 0.0,
        noise_std: float = 0.1,
    ) -> List[float]:
        """
        Generate weekly seasonal pattern (7-day cycle).
        
        Args:
            periods: Number of data points
            peak_day: Day of peak (0=Monday, 6=Sunday)
            amplitude: Pattern amplitude
            baseline: Baseline value
            noise_std: Noise standard deviation
        
        Returns:
            list: Seasonal values
        
        Example:
            >>> # Retail sales with weekend peaks
            >>> sales = generator.weekly(periods=365, peak_day=5, amplitude=5000)
        """
        values = []
        period_length = 7  # Days in a week
        
        for i in range(periods):
            phase = (i % period_length) / period_length * 2 * math.pi
            peak_phase = (peak_day / period_length) * 2 * math.pi
            
            value = amplitude * math.sin(phase - peak_phase + math.pi/2) + baseline
            noise = random.gauss(0, noise_std * amplitude)
            values.append(value + noise)
        
        return values
    
    def monthly(
        self,
        periods: int,
        peak_day: int = 15,
        amplitude: float = 1.0,
        baseline: float = 0.0,
        noise_std: float = 0.1,
    ) -> List[float]:
        """
        Generate monthly seasonal pattern (30-day cycle).
        
        Args:
            periods: Number of data points
            peak_day: Day of peak (1-30)
            amplitude: Pattern amplitude
            baseline: Baseline value
            noise_std: Noise standard deviation
        
        Returns:
            list: Seasonal values
        
        Example:
            >>> # Payroll processing peaks mid-month
            >>> payroll = generator.monthly(periods=365, peak_day=15, amplitude=10000)
        """
        values = []
        period_length = 30  # Days in a month (approximate)
        
        for i in range(periods):
            phase = (i % period_length) / period_length * 2 * math.pi
            peak_phase = (peak_day / period_length) * 2 * math.pi
            
            value = amplitude * math.sin(phase - peak_phase + math.pi/2) + baseline
            noise = random.gauss(0, noise_std * amplitude)
            values.append(value + noise)
        
        return values
    
    def yearly(
        self,
        periods: int,
        peak_day: int = 180,
        amplitude: float = 1.0,
        baseline: float = 0.0,
        noise_std: float = 0.1,
    ) -> List[float]:
        """
        Generate yearly seasonal pattern (365-day cycle).
        
        Args:
            periods: Number of data points
            peak_day: Day of peak (1-365)
            amplitude: Pattern amplitude
            baseline: Baseline value
            noise_std: Noise standard deviation
        
        Returns:
            list: Seasonal values
        
        Example:
            >>> # Temperature with summer peak
            >>> temp = generator.yearly(periods=730, peak_day=200, amplitude=15, baseline=20)
        """
        values = []
        period_length = 365  # Days in a year
        
        for i in range(periods):
            phase = (i % period_length) / period_length * 2 * math.pi
            peak_phase = (peak_day / period_length) * 2 * math.pi
            
            value = amplitude * math.sin(phase - peak_phase + math.pi/2) + baseline
            noise = random.gauss(0, noise_std * amplitude)
            values.append(value + noise)
        
        return values
    
    def multi_seasonal(
        self,
        periods: int,
        components: List[Dict[str, Any]],
        noise_std: float = 0.1,
    ) -> List[float]:
        """
        Combine multiple seasonal components.
        
        Args:
            periods: Number of data points
            components: List of seasonal component configs
            noise_std: Noise standard deviation
        
        Returns:
            list: Combined seasonal values
        
        Example:
            >>> # Daily + weekly pattern
            >>> values = generator.multi_seasonal(
            ...     periods=168,
            ...     components=[
            ...         {'type': 'daily', 'amplitude': 100, 'peak': 12},
            ...         {'type': 'weekly', 'amplitude': 500, 'peak': 6},
            ...     ]
            ... )
        """
        # Initialize with zeros
        values = [0.0] * periods
        
        # Add each seasonal component
        for component in components:
            comp_type = component.get('type', 'daily')
            amplitude = component.get('amplitude', 1.0)
            peak = component.get('peak', 0)
            baseline = component.get('baseline', 0.0)
            
            if comp_type == 'daily':
                comp_values = self.daily(periods, peak_hour=peak, amplitude=amplitude, baseline=baseline, noise_std=0)
            elif comp_type == 'weekly':
                comp_values = self.weekly(periods, peak_day=peak, amplitude=amplitude, baseline=baseline, noise_std=0)
            elif comp_type == 'monthly':
                comp_values = self.monthly(periods, peak_day=peak, amplitude=amplitude, baseline=baseline, noise_std=0)
            elif comp_type == 'yearly':
                comp_values = self.yearly(periods, peak_day=peak, amplitude=amplitude, baseline=baseline, noise_std=0)
            else:
                comp_values = [0.0] * periods
            
            # Add to total
            values = [v + cv for v, cv in zip(values, comp_values)]
        
        # Add noise
        values = [v + random.gauss(0, noise_std) for v in values]
        
        return values
    
    def __repr__(self) -> str:
        """String representation."""
        return "<SeasonalityGenerator>"
