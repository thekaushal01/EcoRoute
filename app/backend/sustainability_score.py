"""
Sustainability Scoring Module

Comprehensive scoring system for route sustainability assessment.
"""

from dataclasses import dataclass
from typing import Dict, List
import numpy as np

from .utils import calculate_time_factor, get_transport_mode_properties


@dataclass
class SustainabilityScore:
    """Data class for sustainability scoring results."""
    overall_score: float
    emissions_score: float
    efficiency_score: float
    health_score: float
    social_score: float
    breakdown: Dict[str, float]
    rating: str


class SustainabilityScorer:
    """
    Comprehensive sustainability scoring engine for routes and transport modes.
    """
    
    # Weight configuration for overall score (must sum to 1.0)
    SCORE_WEIGHTS = {
        "emissions": 0.35,      # Carbon footprint impact
        "efficiency": 0.25,     # Energy efficiency
        "health": 0.20,         # Personal health benefits
        "social": 0.20,         # Social and infrastructure impact
    }
    
    # Score ratings thresholds
    RATING_THRESHOLDS = {
        "excellent": 80,
        "good": 65,
        "fair": 50,
        "poor": 35,
        "very_poor": 0,
    }
    
    def __init__(self):
        """Initialize the SustainabilityScorer."""
        self.score_history = []
    
    def calculate_route_score(
        self,
        distance_km: float,
        transport_mode: str,
        time_minutes: float,
        elevation_gain_m: float = 0.0,
        pollution_level: float = 0.5,
        passengers: int = 1,
    ) -> SustainabilityScore:
        """
        Calculate overall sustainability score for a route.
        
        Args:
            distance_km: Distance in kilometers
            transport_mode: Type of transport
            time_minutes: Travel time in minutes
            elevation_gain_m: Elevation gain in meters
            pollution_level: Air pollution level (0-1)
            passengers: Number of passengers
        
        Returns:
            SustainabilityScore object
        """
        # Calculate component scores
        emissions_score = self._calculate_emissions_score(
            distance_km, transport_mode, passengers
        )
        
        efficiency_score = self._calculate_efficiency_score(
            distance_km, time_minutes, transport_mode
        )
        
        health_score = self._calculate_health_score(
            transport_mode, distance_km, elevation_gain_m
        )
        
        social_score = self._calculate_social_score(
            transport_mode, pollution_level, passengers
        )
        
        # Calculate weighted overall score
        overall_score = (
            emissions_score * self.SCORE_WEIGHTS["emissions"] +
            efficiency_score * self.SCORE_WEIGHTS["efficiency"] +
            health_score * self.SCORE_WEIGHTS["health"] +
            social_score * self.SCORE_WEIGHTS["social"]
        )
        
        overall_score = np.clip(overall_score, 0, 100)
        rating = self._get_rating(overall_score)
        
        result = SustainabilityScore(
            overall_score=overall_score,
            emissions_score=emissions_score,
            efficiency_score=efficiency_score,
            health_score=health_score,
            social_score=social_score,
            breakdown={
                "emissions": emissions_score,
                "efficiency": efficiency_score,
                "health": health_score,
                "social": social_score,
            },
            rating=rating,
        )
        
        self.score_history.append(result)
        return result
    
    def compare_routes(
        self,
        routes: List[Dict],
    ) -> List[SustainabilityScore]:
        """
        Compare sustainability scores for multiple routes.
        
        Args:
            routes: List of route dictionaries with keys:
                   distance_km, transport_mode, time_minutes, elevation_gain_m, etc.
        
        Returns:
            List of SustainabilityScore objects sorted by score
        """
        scores = []
        
        for route in routes:
            score = self.calculate_route_score(
                distance_km=route.get("distance_km", 0),
                transport_mode=route.get("transport_mode", "car"),
                time_minutes=route.get("time_minutes", 0),
                elevation_gain_m=route.get("elevation_gain_m", 0),
                pollution_level=route.get("pollution_level", 0.5),
                passengers=route.get("passengers", 1),
            )
            scores.append(score)
        
        return sorted(scores, key=lambda s: s.overall_score, reverse=True)
    
    def get_score_history(self) -> List[SustainabilityScore]:
        """Get all scoring history."""
        return self.score_history.copy()
    
    def clear_history(self) -> None:
        """Clear scoring history."""
        self.score_history.clear()
    
    @staticmethod
    def _calculate_emissions_score(
        distance_km: float,
        transport_mode: str,
        passengers: int = 1,
    ) -> float:
        """
        Calculate emissions component score (0-100).
        Lower emissions = higher score.
        """
        mode_props = get_transport_mode_properties(transport_mode)
        co2_per_km = mode_props["co2_per_km"]
        
        # Per-passenger emissions
        if passengers > 1 and transport_mode not in ["bicycle", "walking"]:
            co2_per_km = co2_per_km / passengers
        
        total_co2 = distance_km * co2_per_km
        
        # Scoring: 0 kg → 100 points, 10 kg → 0 points (linear)
        if total_co2 <= 0:
            return 100.0
        elif total_co2 >= 10:
            return 0.0
        else:
            return 100 * (1 - total_co2 / 10)
    
    @staticmethod
    def _calculate_efficiency_score(
        distance_km: float,
        time_minutes: float,
        transport_mode: str,
    ) -> float:
        """
        Calculate efficiency component score (0-100).
        Higher efficiency = higher score.
        """
        if time_minutes <= 0:
            return 0.0
        
        speed_kmh = (distance_km / time_minutes) * 60
        
        mode_props = get_transport_mode_properties(transport_mode)
        max_speed = mode_props["speed_kmh"]
        
        # Score based on speed efficiency
        efficiency_ratio = min(speed_kmh / max_speed, 1.0)
        return efficiency_ratio * 100
    
    @staticmethod
    def _calculate_health_score(
        transport_mode: str,
        distance_km: float,
        elevation_gain_m: float = 0.0,
    ) -> float:
        """
        Calculate health component score (0-100).
        Active modes and physical activity = higher score.
        """
        health_factors = {
            "walking": 100,
            "bicycle": 90,
            "car": 10,
            "bus": 25,
            "train": 30,
            "electric_car": 15,
        }
        
        base_score = health_factors.get(transport_mode.lower(), 20)
        
        # Bonus for elevation (climbing)
        elevation_bonus = min((elevation_gain_m / 100) * 5, 15)
        
        return min(base_score + elevation_bonus, 100)
    
    @staticmethod
    def _calculate_social_score(
        transport_mode: str,
        pollution_level: float,
        passengers: int = 1,
    ) -> float:
        """
        Calculate social component score (0-100).
        Considers pollution reduction and shared transport benefits.
        """
        # Base social score by transport mode
        social_factors = {
            "walking": 95,      # Best for air quality and community
            "bicycle": 85,      # Good for air quality
            "bus": 80,          # Reduces congestion
            "train": 75,        # Good public infrastructure
            "electric_car": 60, # Some benefit to air quality
            "car": 20,          # Increases pollution and congestion
        }
        
        base_score = social_factors.get(transport_mode.lower(), 30)
        
        # Adjust for pollution level
        pollution_penalty = pollution_level * 20
        
        # Bonus for shared transport
        passenger_bonus = 0
        if passengers > 1 and transport_mode not in ["bicycle", "walking"]:
            passenger_bonus = min((passengers - 1) * 5, 15)
        
        score = base_score - pollution_penalty + passenger_bonus
        return np.clip(score, 0, 100)
    
    @staticmethod
    def _get_rating(score: float) -> str:
        """Get rating string for a score."""
        for rating, threshold in sorted(
            SustainabilityScorer.RATING_THRESHOLDS.items(),
            key=lambda x: x[1],
            reverse=True
        ):
            if score >= threshold:
                return rating
        return "very_poor"
