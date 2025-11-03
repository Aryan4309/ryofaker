"""
CDC Generator - Change Data Capture Events
===========================================

Generate CDC (Change Data Capture) event streams for testing
streaming data pipelines, Kafka consumers, and real-time ETL.
"""

import random
import time
from datetime import datetime
from typing import Any, Dict, Generator, List, Optional

from ryofaker.config import (
    DEFAULT_CDC_DELETE_WEIGHT,
    DEFAULT_CDC_INSERT_WEIGHT,
    DEFAULT_CDC_OPERATIONS,
    DEFAULT_CDC_UPDATE_WEIGHT,
)


class CDCGenerator:
    """
    Generate CDC event streams.
    
    CDC Events:
    - INSERT: New record creation
    - UPDATE: Record modification
    - DELETE: Record deletion
    
    Features:
    - Configurable operation weights
    - Realistic timing patterns
    - Event metadata (timestamp, sequence, operation)
    - Schema-based data generation
    
    Example:
        >>> from ryofaker import RyoFaker
        >>> rf = RyoFaker()
        >>> generator = CDCGenerator(rf)
        >>> 
        >>> # Generate CDC stream for 60 seconds
        >>> schema = {'user_id': 'uuid4', 'name': 'name', 'email': 'email'}
        >>> for event in generator.stream(schema, duration_seconds=60):
        ...     print(event['operation'], event['timestamp'])
        ...     # Process event...
    """
    
    def __init__(self, faker_instance):
        """
        Initialize CDC generator.
        
        Args:
            faker_instance: RyoFaker instance for data generation
        """
        self.faker = faker_instance
        self._sequence_number = 0
        self._active_records = {}  # Track records for UPDATE/DELETE
    
    def stream(
        self,
        schema: Dict[str, Any],
        duration_seconds: int = 60,
        operations: Optional[List[str]] = None,
        insert_weight: float = DEFAULT_CDC_INSERT_WEIGHT,
        update_weight: float = DEFAULT_CDC_UPDATE_WEIGHT,
        delete_weight: float = DEFAULT_CDC_DELETE_WEIGHT,
        events_per_second: float = 1.0,
    ) -> Generator[Dict[str, Any], None, None]:
        """
        Generate CDC event stream.
        
        Args:
            schema: Data schema for events
            duration_seconds: How long to generate events
            operations: List of operations to include (None = all)
            insert_weight: Probability weight for INSERT
            update_weight: Probability weight for UPDATE
            delete_weight: Probability weight for DELETE
            events_per_second: Target event rate
        
        Yields:
            dict: CDC event
        
        Example:
            >>> for event in generator.stream(schema={...}, duration_seconds=30):
            ...     kafka_producer.send('cdc-topic', event)
        """
        if operations is None:
            operations = DEFAULT_CDC_OPERATIONS
        
        # Normalize weights
        total_weight = insert_weight + update_weight + delete_weight
        weights = {
            'INSERT': insert_weight / total_weight,
            'UPDATE': update_weight / total_weight,
            'DELETE': delete_weight / total_weight,
        }
        
        start_time = time.time()
        end_time = start_time + duration_seconds
        
        sleep_interval = 1.0 / events_per_second if events_per_second > 0 else 0.1
        
        while time.time() < end_time:
            # Select operation
            operation = self._select_operation(operations, weights)
            
            # Generate event
            event = self._generate_event(operation, schema)
            
            yield event
            
            # Sleep to maintain target rate
            time.sleep(sleep_interval)
    
    def _select_operation(
        self,
        operations: List[str],
        weights: Dict[str, float],
    ) -> str:
        """Select CDC operation based on weights."""
        # Filter operations
        valid_ops = [op for op in operations if op in weights]
        
        # If no records exist, must INSERT
        if not self._active_records:
            return 'INSERT'
        
        # Weighted random selection
        op_weights = [weights[op] for op in valid_ops]
        return random.choices(valid_ops, weights=op_weights, k=1)[0]
    
    def _generate_event(
        self,
        operation: str,
        schema: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate a single CDC event."""
        self._sequence_number += 1
        
        event = {
            'operation': operation,
            'timestamp': datetime.now().isoformat(),
            'sequence_number': self._sequence_number,
        }
        
        if operation == 'INSERT':
            # Generate new record
            data = self._generate_record(schema)
            event['data'] = data
            event['before'] = None
            event['after'] = data
            
            # Track record
            record_id = data.get('id', self._sequence_number)
            self._active_records[record_id] = data
        
        elif operation == 'UPDATE':
            # Select random existing record
            if not self._active_records:
                # No records to update, do INSERT instead
                return self._generate_event('INSERT', schema)
            
            record_id = random.choice(list(self._active_records.keys()))
            old_data = self._active_records[record_id].copy()
            
            # Generate updated data
            new_data = self._generate_record(schema)
            new_data['id'] = record_id  # Preserve ID
            
            event['data'] = new_data
            event['before'] = old_data
            event['after'] = new_data
            event['record_id'] = record_id
            
            # Update tracking
            self._active_records[record_id] = new_data
        
        elif operation == 'DELETE':
            # Select random existing record
            if not self._active_records:
                # No records to delete, do INSERT instead
                return self._generate_event('INSERT', schema)
            
            record_id = random.choice(list(self._active_records.keys()))
            old_data = self._active_records[record_id]
            
            event['data'] = old_data
            event['before'] = old_data
            event['after'] = None
            event['record_id'] = record_id
            
            # Remove from tracking
            del self._active_records[record_id]
        
        return event
    
    def _generate_record(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Generate record data based on schema."""
        record = {}
        
        for col_name, col_spec in schema.items():
            # Handle simple provider name
            if isinstance(col_spec, str):
                provider_name = col_spec
                args = {}
            # Handle dict with provider and args
            elif isinstance(col_spec, dict):
                provider_name = col_spec.get('provider', col_spec.get('type', 'word'))
                args = col_spec.get('args', {})
            else:
                provider_name = 'word'
                args = {}
            
            # Generate value
            provider_method = getattr(self.faker, provider_name, None)
            if provider_method:
                record[col_name] = provider_method(**args)
            else:
                record[col_name] = None
        
        return record
    
    def generate_batch(
        self,
        schema: Dict[str, Any],
        num_events: int = 100,
        operations: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> List[Dict[str, Any]]:
        """
        Generate batch of CDC events (non-streaming).
        
        Args:
            schema: Data schema
            num_events: Number of events to generate
            operations: Operations to include
            **kwargs: Additional parameters
        
        Returns:
            list: CDC events
        
        Example:
            >>> events = generator.generate_batch(schema={...}, num_events=1000)
        """
        events = []
        
        # Use stream but collect all events
        for i, event in enumerate(self.stream(
            schema=schema,
            duration_seconds=999999,  # Large duration
            operations=operations,
            events_per_second=999999,  # Fast generation
            **kwargs,
        )):
            events.append(event)
            if i >= num_events - 1:
                break
        
        return events
    
    def reset(self) -> None:
        """Reset sequence number and active records."""
        self._sequence_number = 0
        self._active_records.clear()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get CDC generation statistics."""
        return {
            'total_events_generated': self._sequence_number,
            'active_records': len(self._active_records),
        }
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<CDCGenerator(events={self._sequence_number}, active_records={len(self._active_records)})>"
