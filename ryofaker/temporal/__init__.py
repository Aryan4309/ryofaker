"""
RyoFaker Temporal Module
========================

Time-series data generation and CDC event simulation.

This module provides:
- Time-series data with trends and patterns
- CDC (Change Data Capture) event streams
- Late-arriving data simulation
- Seasonal pattern generators

Example:
    >>> from ryofaker import RyoFaker
    >>> from ryofaker.temporal import TemporalGenerator
    >>> 
    >>> rf = RyoFaker()
    >>> temporal = TemporalGenerator(rf)
    >>> 
    >>> # Generate time-series
    >>> ts_data = temporal.generate_timeseries(
    ...     start='2025-01-01',
    ...     periods=365,
    ...     freq='D',
    ...     pattern='linear',
    ... )
    >>> 
    >>> # Generate CDC stream
    >>> for event in temporal.cdc_stream(schema={...}, duration_seconds=60):
    ...     print(event)
"""

from ryofaker.temporal.cdc import CDCGenerator
from ryofaker.temporal.late_arrival import LateArrivalSimulator
from ryofaker.temporal.seasonality import SeasonalityGenerator
from ryofaker.temporal.timeseries import TimeSeriesGenerator

# Main generator class
from ryofaker.temporal.generator import TemporalGenerator

__all__ = (
    "TemporalGenerator",
    "TimeSeriesGenerator",
    "CDCGenerator",
    "LateArrivalSimulator",
    "SeasonalityGenerator",
)
