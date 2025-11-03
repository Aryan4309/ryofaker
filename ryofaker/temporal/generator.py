"""
Temporal Generator - Main Orchestration
========================================

Main coordinator for all temporal data generation features.
"""

from typing import Any, Dict, Optional

from ryofaker.temporal.cdc import CDCGenerator
from ryofaker.temporal.late_arrival import LateArrivalSimulator
from ryofaker.temporal.seasonality import SeasonalityGenerator
from ryofaker.temporal.timeseries import TimeSeriesGenerator


class TemporalGenerator:
    """
    Main temporal data generator coordinator.
    
    Combines:
    - Time-series generation
    - CDC event streams
    - Late arrival simulation
    - Seasonal patterns
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker()
        >>> temporal = rf.temporal
        >>> 
        >>> # Generate time-series
        >>> ts = temporal.generate_timeseries('2025-01-01', 365, 'D', 'seasonal')
        >>> 
        >>> # Generate CDC stream
        >>> for event in temporal.cdc_stream(schema={...}, duration_seconds=60):
        ...     process(event)
    """
    
    def __init__(self, faker_instance):
        """
        Initialize TemporalGenerator.
        
        Args:
            faker_instance: RyoFaker instance
        """
        self.faker = faker_instance
        self.timeseries = TimeSeriesGenerator()
        self.cdc = CDCGenerator(faker_instance)
        self.late_arrival = LateArrivalSimulator()
        self.seasonality = SeasonalityGenerator()
    
    # Delegate to sub-generators
    def generate_timeseries(self, start, periods, freq='D', pattern='linear', **kwargs):
        """Generate time-series data."""
        return self.timeseries.generate(start, periods, freq, pattern, **kwargs)
    
    def cdc_stream(self, schema: Dict[str, Any], duration_seconds: int = 60, **kwargs):
        """Generate CDC event stream."""
        return self.cdc.stream(schema, duration_seconds, **kwargs)
    
    def inject_delays(self, events, delay_rate: float = 0.1, **kwargs):
        """Inject late arrivals."""
        return self.late_arrival.inject_delays(events, delay_rate, **kwargs)
    
    def generate_seasonal(self, periods: int, seasonal_type: str = 'daily', **kwargs):
        """Generate seasonal pattern."""
        if seasonal_type == 'daily':
            return self.seasonality.daily(periods, **kwargs)
        elif seasonal_type == 'weekly':
            return self.seasonality.weekly(periods, **kwargs)
        elif seasonal_type == 'monthly':
            return self.seasonality.monthly(periods, **kwargs)
        elif seasonal_type == 'yearly':
            return self.seasonality.yearly(periods, **kwargs)
        else:
            raise ValueError(f"Unknown seasonal type: {seasonal_type}")
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<TemporalGenerator(faker={self.faker})>"
