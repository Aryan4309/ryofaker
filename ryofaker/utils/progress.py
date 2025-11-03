"""
Progress Tracking
=================

Progress bar integration for data generation.
"""

from typing import Any, Iterable, Optional

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False


class ProgressTracker:
    """
    Progress tracking with tqdm integration.
    
    Features:
    - Automatic progress bars for data generation
    - ETA and speed estimates
    - Memory-efficient iteration
    - Customizable display
    
    Example:
        >>> from ryofaker.utils import ProgressTracker
        >>> 
        >>> tracker = ProgressTracker()
        >>> 
        >>> # Track progress
        >>> for i in tracker.track(range(10000), desc="Generating users"):
        ...     user = rf.user()
    """
    
    def __init__(self, enabled: bool = True, use_tqdm: bool = True):
        """
        Initialize progress tracker.
        
        Args:
            enabled: Enable progress tracking
            use_tqdm: Use tqdm library if available
        """
        self.enabled = enabled
        self.use_tqdm = use_tqdm and TQDM_AVAILABLE
        self._active_bars = []
    
    def track(
        self,
        iterable: Iterable,
        desc: str = "Generating",
        total: Optional[int] = None,
        unit: str = "rows",
        **kwargs: Any,
    ) -> Iterable:
        """
        Track progress of iterable.
        
        Args:
            iterable: Iterable to track
            desc: Description text
            total: Total iterations (auto-detected if None)
            unit: Unit name for display
            **kwargs: Additional tqdm parameters
        
        Returns:
            Wrapped iterable with progress tracking
        
        Example:
            >>> for i in tracker.track(range(1000)):
            ...     # Generate data
            ...     pass
        """
        if not self.enabled:
            return iterable
        
        if self.use_tqdm:
            bar = tqdm(
                iterable,
                desc=desc,
                total=total,
                unit=unit,
                **kwargs,
            )
            self._active_bars.append(bar)
            return bar
        else:
            # Fallback: simple iteration counter
            return self._simple_progress(iterable, desc, total)
    
    def _simple_progress(self, iterable, desc: str, total: Optional[int]) -> Iterable:
        """Simple progress without tqdm."""
        count = 0
        for item in iterable:
            count += 1
            if count % 1000 == 0:
                if total:
                    print(f"{desc}: {count}/{total} ({count/total*100:.1f}%)")
                else:
                    print(f"{desc}: {count}")
            yield item
    
    def manual_progress(
        self,
        total: int,
        desc: str = "Processing",
        **kwargs: Any,
    ):
        """
        Create manual progress bar (update manually).
        
        Args:
            total: Total iterations
            desc: Description
            **kwargs: Additional parameters
        
        Returns:
            Progress bar object
        
        Example:
            >>> bar = tracker.manual_progress(total=1000)
            >>> for i in range(1000):
            ...     # Do work
            ...     bar.update(1)
            >>> bar.close()
        """
        if not self.enabled or not self.use_tqdm:
            return _DummyProgressBar()
        
        bar = tqdm(total=total, desc=desc, **kwargs)
        self._active_bars.append(bar)
        return bar
    
    def close_all(self) -> None:
        """
        Close all active progress bars.
        
        Example:
            >>> tracker.close_all()
        """
        for bar in self._active_bars:
            try:
                bar.close()
            except Exception:
                pass
        self._active_bars.clear()
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<ProgressTracker(enabled={self.enabled}, tqdm={self.use_tqdm})>"


class _DummyProgressBar:
    """Dummy progress bar when tqdm not available."""
    
    def update(self, n: int = 1):
        """Dummy update."""
        pass
    
    def close(self):
        """Dummy close."""
        pass
    
    def __enter__(self):
        """Enter context."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context."""
        self.close()
        return False
