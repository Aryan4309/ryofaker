"""
Late Arrival Simulator
=======================

Simulate late-arriving data for testing stream processing,
event time vs processing time handling, and watermarking logic.
"""

import random
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import pandas as pd


class LateArrivalSimulator:
    """
    Simulate late-arriving data.
    
    Use cases:
    - Testing streaming pipelines with out-of-order events
    - Validating watermark logic in Spark/Flink
    - Simulating network delays, retries, and failures
    
    Example:
        >>> simulator = LateArrivalSimulator()
        >>> 
        >>> # Inject late arrivals into time-series
        >>> events = [...]  # Original events
        >>> delayed_events = simulator.inject_delays(events, delay_rate=0.1)
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize late arrival simulator.
        
        Args:
            seed: Random seed
        """
        self.seed = seed
        if seed is not None:
            random.seed(seed)
    
    def inject_delays(
        self,
        events: List[Dict[str, Any]],
        delay_rate: float = 0.1,
        min_delay_seconds: int = 60,
        max_delay_seconds: int = 3600,
        timestamp_field: str = 'timestamp',
    ) -> List[Dict[str, Any]]:
        """
        Inject random delays into events.
        
        Args:
            events: List of event dictionaries
            delay_rate: Percentage of events to delay (0.0 to 1.0)
            min_delay_seconds: Minimum delay
            max_delay_seconds: Maximum delay
            timestamp_field: Name of timestamp field
        
        Returns:
            list: Events with some delayed
        
        Example:
            >>> delayed = simulator.inject_delays(events, delay_rate=0.2)
        """
        delayed_events = []
        num_events = len(events)
        num_to_delay = int(num_events * delay_rate)
        
        # Select random events to delay
        delay_indices = set(random.sample(range(num_events), num_to_delay))
        
        for idx, event in enumerate(events):
            event_copy = event.copy()
            
            if idx in delay_indices:
                # Apply delay
                original_ts = event_copy[timestamp_field]
                if isinstance(original_ts, str):
                    original_ts = datetime.fromisoformat(original_ts.replace('Z', '+00:00'))
                
                delay_seconds = random.randint(min_delay_seconds, max_delay_seconds)
                delayed_ts = original_ts + timedelta(seconds=delay_seconds)
                
                event_copy[timestamp_field] = delayed_ts.isoformat()
                event_copy['_delayed'] = True
                event_copy['_delay_seconds'] = delay_seconds
            
            delayed_events.append(event_copy)
        
        return delayed_events
    
    def inject_clustered_delays(
        self,
        events: List[Dict[str, Any]],
        num_clusters: int = 3,
        cluster_size: int = 10,
        delay_seconds: int = 300,
        timestamp_field: str = 'timestamp',
    ) -> List[Dict[str, Any]]:
        """
        Inject clustered delays (e.g., network outage affecting multiple events).
        
        Args:
            events: List of events
            num_clusters: Number of delay clusters
            cluster_size: Size of each cluster
            delay_seconds: Delay to apply
            timestamp_field: Timestamp field name
        
        Returns:
            list: Events with clustered delays
        
        Example:
            >>> # Simulate 3 network outages affecting 10 events each
            >>> delayed = simulator.inject_clustered_delays(events, num_clusters=3, cluster_size=10)
        """
        delayed_events = events.copy()
        num_events = len(events)
        
        for _ in range(num_clusters):
            # Select random start position for cluster
            start_idx = random.randint(0, max(0, num_events - cluster_size))
            
            # Apply delay to cluster
            for idx in range(start_idx, min(start_idx + cluster_size, num_events)):
                event = delayed_events[idx]
                original_ts = event[timestamp_field]
                
                if isinstance(original_ts, str):
                    original_ts = datetime.fromisoformat(original_ts.replace('Z', '+00:00'))
                
                delayed_ts = original_ts + timedelta(seconds=delay_seconds)
                event[timestamp_field] = delayed_ts.isoformat()
                event['_delayed'] = True
                event['_delay_seconds'] = delay_seconds
        
        return delayed_events
    
    def create_out_of_order_events(
        self,
        num_events: int = 100,
        out_of_order_rate: float = 0.2,
    ) -> List[Dict[str, Any]]:
        """
        Create events with timestamps out of order.
        
        Args:
            num_events: Number of events
            out_of_order_rate: Percentage out of order
        
        Returns:
            list: Events with out-of-order timestamps
        
        Example:
            >>> events = simulator.create_out_of_order_events(100, 0.3)
        """
        # Generate ordered events
        events = []
        base_time = datetime.now()
        
        for i in range(num_events):
            events.append({
                'id': i,
                'timestamp': (base_time + timedelta(seconds=i)).isoformat(),
                'value': random.random(),
            })
        
        # Shuffle some events
        num_to_shuffle = int(num_events * out_of_order_rate)
        shuffle_indices = random.sample(range(num_events), num_to_shuffle)
        
        # Swap pairs
        for i in range(0, len(shuffle_indices) - 1, 2):
            idx1 = shuffle_indices[i]
            idx2 = shuffle_indices[i + 1]
            
            # Swap timestamps
            events[idx1]['timestamp'], events[idx2]['timestamp'] = \
                events[idx2]['timestamp'], events[idx1]['timestamp']
            
            events[idx1]['_out_of_order'] = True
            events[idx2]['_out_of_order'] = True
        
        return events
    
    def __repr__(self) -> str:
        """String representation."""
        return "<LateArrivalSimulator>"
