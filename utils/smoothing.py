"""
Coordinate smoothing utilities.
Provides low-pass filtering for hand landmarks to reduce jitter.
"""

import numpy as np
from collections import deque


class ExponentialSmoother:
    """
    Exponential moving average filter for 2D coordinates.
    Reduces jitter while maintaining responsiveness.
    """

    def __init__(self, alpha=0.4):
        """
        Args:
            alpha: smoothing factor (0-1). Lower = smoother but laggier.
        """
        self.alpha = alpha
        self._value = None

    def update(self, new_value):
        """
        Apply smoothing to a new value.
        
        Args:
            new_value: tuple/list of coordinates (x, y) or (x, y, z)
            
        Returns:
            smoothed value as numpy array
        """
        new_value = np.array(new_value, dtype=np.float64)

        if self._value is None:
            self._value = new_value.copy()
        else:
            self._value += self.alpha * (new_value - self._value)

        return self._value.copy()

    def reset(self):
        """Reset the smoother state."""
        self._value = None

    @property
    def value(self):
        return self._value


class LandmarkSmoother:
    """
    Smooths all 21 hand landmarks simultaneously.
    """

    def __init__(self, num_landmarks=21, alpha=0.4):
        self.smoothers = [
            ExponentialSmoother(alpha) for _ in range(num_landmarks)
        ]

    def update(self, landmarks):
        """
        Smooth all landmarks.
        
        Args:
            landmarks: list of (x, y, z) or (x, y) tuples
            
        Returns:
            list of smoothed tuples
        """
        smoothed = []
        for i, lm in enumerate(landmarks):
            s = self.smoothers[i].update(lm)
            smoothed.append(tuple(s))
        return smoothed

    def reset(self):
        """Reset all smoothers."""
        for s in self.smoothers:
            s.reset()


class MovingAverageSmoother:
    """
    Simple moving average over N frames.
    Good for gesture classification confidence smoothing.
    """

    def __init__(self, window_size=5):
        self.window_size = window_size
        self._buffer = deque(maxlen=window_size)

    def update(self, value):
        """Add a value and return the running average."""
        self._buffer.append(value)
        return sum(self._buffer) / len(self._buffer)

    def reset(self):
        """Clear the buffer."""
        self._buffer.clear()
