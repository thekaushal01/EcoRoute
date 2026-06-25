"""
Utility functions for EcoRoute backend modules.
"""

import numpy as np
from typing import Dict, List, Tuple


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate great circle distance between two points on Earth (in kilometers).
    
    Args:
        lat1, lon1: Starting point coordinates
        lat2, lon2: Ending point coordinates
    
    Returns:
        Distance in kilometers
    """
    R = 6371  # Earth's radius in kilometers
    
    lat1_rad = np.radians(lat1)
    lon1_rad = np.radians(lon1)
    lat2_rad = np.radians(lat2)
    lon2_rad = np.radians(lon2)
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2) ** 2
    c = 2 * np.arcsin(np.sqrt(a))
    
    return R * c


def normalize_features(features: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Normalize features using min-max scaling.
    
    Args:
        features: Input feature array
    
    Returns:
        Tuple of (normalized_features, min_vals, max_vals)
    """
    min_vals = np.min(features, axis=0)
    max_vals = np.max(features, axis=0)
    
    # Avoid division by zero
    range_vals = max_vals - min_vals
    range_vals[range_vals == 0] = 1
    
    normalized = (features - min_vals) / range_vals
    
    return normalized, min_vals, max_vals


def calculate_time_factor(hour: int) -> float:
    """
    Calculate congestion factor based on time of day.
    
    Args:
        hour: Hour of day (0-23)
    
    Returns:
        Time factor multiplier (0.8-1.5)
    """
    # Peak hours: 7-9 AM and 5-7 PM
    peak_hours = [7, 8, 9, 17, 18, 19]
    
    if hour in peak_hours:
        return 1.5
    elif hour in [6, 10, 16, 20]:
        return 1.2
    elif hour in [22, 23, 0, 1, 2]:
        return 0.8
    else:
        return 1.0


def get_transport_mode_properties(mode: str) -> Dict[str, float]:
    """
    Get properties for different transport modes.
    
    Args:
        mode: Transport mode (car, bus, bicycle, walking, etc.)
    
    Returns:
        Dictionary with mode properties
    """
    modes = {
        "car": {
            "co2_per_km": 0.21,  # kg CO2 per km
            "efficiency": 0.6,
            "speed_kmh": 50,
            "capacity": 5,
        },
        "bus": {
            "co2_per_km": 0.089,
            "efficiency": 0.8,
            "speed_kmh": 40,
            "capacity": 60,
        },
        "bicycle": {
            "co2_per_km": 0.0,
            "efficiency": 1.0,
            "speed_kmh": 20,
            "capacity": 1,
        },
        "walking": {
            "co2_per_km": 0.0,
            "efficiency": 1.0,
            "speed_kmh": 5,
            "capacity": 1,
        },
        "electric_car": {
            "co2_per_km": 0.05,
            "efficiency": 0.9,
            "speed_kmh": 55,
            "capacity": 5,
        },
        "train": {
            "co2_per_km": 0.041,
            "efficiency": 0.85,
            "speed_kmh": 80,
            "capacity": 500,
        },
    }
    
    return modes.get(mode.lower(), modes["car"])


def scale_features(features: np.ndarray, min_vals: np.ndarray, max_vals: np.ndarray) -> np.ndarray:
    """
    Scale features using pre-computed min and max values.
    
    Args:
        features: Input features
        min_vals: Minimum values for scaling
        max_vals: Maximum values for scaling
    
    Returns:
        Scaled features
    """
    range_vals = max_vals - min_vals
    range_vals[range_vals == 0] = 1
    
    return (features - min_vals) / range_vals
