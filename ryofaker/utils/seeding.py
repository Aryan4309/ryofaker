"""
Seed Management
===============

Advanced seed management for reproducible data generation.
"""

import random
from typing import Any, Dict, Optional

import numpy as np


class SeedManager:
    """
    Advanced seed management for reproducible data generation.
    
    Features:
    - Global seed setting (Python random, NumPy, Faker)
    - Seed state saving and restoration
    - Per-operation seed isolation
    - Seed sequences for parallel generation
    
    Example:
        >>> from ryofaker.utils import SeedManager
        >>> 
        >>> manager = SeedManager()
        >>> 
        >>> # Set global seed
        >>> manager.set_seed(42)
        >>> 
        >>> # Save state
        >>> state = manager.save_state()
        >>> 
        >>> # Restore state
        >>> manager.restore_state(state)
    """
    
    def __init__(self):
        """Initialize seed manager."""
        self._seed_history = []
        self._saved_states = {}
    
    def set_seed(self, seed: int) -> None:
        """
        Set global seed for all random number generators.
        
        Args:
            seed: Random seed value
        
        Example:
            >>> manager.set_seed(42)
        """
        # Python random
        random.seed(seed)
        
        # NumPy
        try:
            np.random.seed(seed)
        except Exception:
            pass
        
        # Faker (will be handled by RyoFaker instance)
        
        # Track seed
        self._seed_history.append(seed)
    
    def get_current_seed(self) -> Optional[int]:
        """
        Get most recently set seed.
        
        Returns:
            int: Current seed or None
        
        Example:
            >>> seed = manager.get_current_seed()
        """
        return self._seed_history[-1] if self._seed_history else None
    
    def get_seed_history(self) -> list:
        """
        Get history of all seeds used.
        
        Returns:
            list: Seed history
        
        Example:
            >>> history = manager.get_seed_history()
        """
        return self._seed_history.copy()
    
    def save_state(self, name: str = 'default') -> Dict[str, Any]:
        """
        Save current random state.
        
        Args:
            name: State name
        
        Returns:
            dict: Saved state
        
        Example:
            >>> state = manager.save_state('before_generation')
        """
        state = {
            'python_random': random.getstate(),
            'numpy_random': np.random.get_state() if np is not None else None,
            'seed': self.get_current_seed(),
        }
        
        self._saved_states[name] = state
        return state
    
    def restore_state(self, name: str = 'default') -> None:
        """
        Restore previously saved random state.
        
        Args:
            name: State name
        
        Example:
            >>> manager.restore_state('before_generation')
        """
        if name not in self._saved_states:
            raise ValueError(f"No saved state with name: {name}")
        
        state = self._saved_states[name]
        
        # Restore Python random
        random.setstate(state['python_random'])
        
        # Restore NumPy random
        if state['numpy_random'] is not None and np is not None:
            np.random.set_state(state['numpy_random'])
    
    def generate_seed_sequence(self, count: int, base_seed: int = None) -> list:
        """
        Generate sequence of seeds for parallel generation.
        
        Args:
            count: Number of seeds to generate
            base_seed: Base seed (uses current if None)
        
        Returns:
            list: Sequence of seeds
        
        Example:
            >>> seeds = manager.generate_seed_sequence(10)
            >>> # Use seeds[0], seeds[1], etc. for parallel workers
        """
        if base_seed is None:
            base_seed = self.get_current_seed() or 0
        
        # Generate deterministic seed sequence
        return [base_seed + i * 1000 for i in range(count)]
    
    def with_seed(self, seed: int):
        """
        Context manager for temporary seed changes.
        
        Args:
            seed: Temporary seed
        
        Example:
            >>> with manager.with_seed(999):
            ...     # Generate data with seed 999
            ...     data = rf.name()
            >>> # Seed is restored after context
        """
        return _SeedContext(self, seed)
    
    def reset(self) -> None:
        """
        Reset seed manager state.
        
        Example:
            >>> manager.reset()
        """
        self._seed_history.clear()
        self._saved_states.clear()
    
    def __repr__(self) -> str:
        """String representation."""
        current_seed = self.get_current_seed()
        return f"<SeedManager(current_seed={current_seed}, history_length={len(self._seed_history)})>"


class _SeedContext:
    """Context manager for temporary seed changes."""
    
    def __init__(self, manager: SeedManager, seed: int):
        """Initialize context."""
        self.manager = manager
        self.seed = seed
        self.saved_state = None
    
    def __enter__(self):
        """Enter context."""
        self.saved_state = self.manager.save_state('_temp_context')
        self.manager.set_seed(self.seed)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context."""
        self.manager.restore_state('_temp_context')
        return False
