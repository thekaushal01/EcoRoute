"""
AI Recommendations Module

Generate intelligent, eco-friendly recommendations using ML insights.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple
import numpy as np

from .utils import get_transport_mode_properties
from .carbon_calc import CarbonCalculator
from .sustainability_score import SustainabilityScorer


@dataclass
class Recommendation:
    """Data class for a single recommendation."""
    title: str
    description: str
    transport_mode: str
    estimated_co2_reduction_kg: float
    estimated_time_difference_minutes: float
    difficulty_level: str  # easy, medium, hard
    impact_score: float  # 0-100
    category: str  # "mode_switch", "timing", "route", "behavior"


class RecommendationEngine:
    """
    AI-powered recommendation engine for eco-friendly route alternatives.
    """
    
    def __init__(self):
        """Initialize the RecommendationEngine."""
        self.carbon_calc = CarbonCalculator()
        self.scorer = SustainabilityScorer()
        self.recommendation_history = []
    
    def generate_recommendations(
        self,
        current_distance_km: float,
        current_mode: str,
        current_time_minutes: float,
        time_of_day: int = 12,
        passengers: int = 1,
        user_preferences: Dict = None,
    ) -> List[Recommendation]:
        """
        Generate personalized eco-friendly recommendations.
        
        Args:
            current_distance_km: Distance of current planned route
            current_mode: Current transport mode
            current_time_minutes: Current estimated travel time
            time_of_day: Hour of day (0-23)
            passengers: Number of passengers
            user_preferences: Dictionary with user preferences
        
        Returns:
            List of Recommendation objects sorted by impact
        """
        if user_preferences is None:
            user_preferences = {}
        
        recommendations = []
        
        # Mode switching recommendations
        mode_recs = self._recommend_mode_switch(
            current_distance_km, current_mode, current_time_minutes, passengers
        )
        recommendations.extend(mode_recs)
        
        # Timing recommendations
        timing_recs = self._recommend_timing_optimization(
            current_distance_km, current_mode, time_of_day
        )
        recommendations.extend(timing_recs)
        
        # Behavior recommendations
        behavior_recs = self._recommend_behavior_changes(
            current_distance_km, current_mode, passengers
        )
        recommendations.extend(behavior_recs)
        
        # Filter based on user preferences
        recommendations = self._filter_by_preferences(
            recommendations, user_preferences
        )
        
        # Sort by impact score
        recommendations.sort(key=lambda r: r.impact_score, reverse=True)
        
        self.recommendation_history.extend(recommendations)
        return recommendations
    
    def estimate_annual_impact(
        self,
        current_mode: str,
        daily_distance_km: float,
        recommended_mode: str,
        work_days_per_year: int = 250,
    ) -> Dict:
        """
        Estimate annual impact of switching transport modes.
        
        Args:
            current_mode: Current transport mode
            daily_distance_km: Daily commute distance
            recommended_mode: Recommended transport mode
            work_days_per_year: Working days per year
        
        Returns:
            Dictionary with impact estimates
        """
        annual_distance = daily_distance_km * work_days_per_year
        
        current_emissions = self.carbon_calc.calculate_emissions(
            annual_distance, current_mode
        )
        
        recommended_emissions = self.carbon_calc.calculate_emissions(
            annual_distance, recommended_mode
        )
        
        co2_reduction = current_emissions.co2_kg - recommended_emissions.co2_kg
        
        # Calculate equivalent trees needed to offset
        kg_per_tree_per_year = 21  # Average tree absorbs ~21 kg CO2/year
        trees_offset = co2_reduction / kg_per_tree_per_year if kg_per_tree_per_year > 0 else 0
        
        return {
            "current_mode": current_mode,
            "recommended_mode": recommended_mode,
            "annual_distance_km": annual_distance,
            "current_annual_co2_kg": current_emissions.co2_kg,
            "recommended_annual_co2_kg": recommended_emissions.co2_kg,
            "co2_reduction_kg": co2_reduction,
            "co2_reduction_percent": (co2_reduction / current_emissions.co2_kg * 100) if current_emissions.co2_kg > 0 else 0,
            "trees_equivalent": trees_offset,
            "monthly_co2_reduction_kg": co2_reduction / 12,
        }
    
    def get_recommendation_history(self) -> List[Recommendation]:
        """Get all recommendations made."""
        return self.recommendation_history.copy()
    
    def clear_history(self) -> None:
        """Clear recommendation history."""
        self.recommendation_history.clear()
    
    def _recommend_mode_switch(
        self,
        distance_km: float,
        current_mode: str,
        current_time_minutes: float,
        passengers: int,
    ) -> List[Recommendation]:
        """Generate mode switching recommendations."""
        recommendations = []
        modes = ["electric_car", "bus", "train", "bicycle", "walking"]
        
        current_emissions = self.carbon_calc.calculate_emissions(
            distance_km, current_mode, passengers
        )
        
        for mode in modes:
            if mode == current_mode:
                continue
            
            alternative_emissions = self.carbon_calc.calculate_emissions(
                distance_km, mode, passengers
            )
            
            # Estimate time (simplified)
            mode_props = get_transport_mode_properties(mode)
            estimated_speed = mode_props["speed_kmh"]
            estimated_time = (distance_km / estimated_speed) * 60
            time_diff = estimated_time - current_time_minutes
            
            co2_reduction = current_emissions.co2_kg - alternative_emissions.co2_kg
            
            if co2_reduction > 0.1:  # Only if meaningful reduction
                difficulty = self._assess_mode_switch_difficulty(
                    current_mode, mode, time_diff
                )
                impact = self._calculate_recommendation_impact(
                    co2_reduction, time_diff, difficulty
                )
                
                recommendations.append(Recommendation(
                    title=f"Switch to {mode.replace('_', ' ').title()}",
                    description=f"Consider using {mode} instead of {current_mode}. "
                               f"This could reduce emissions by {co2_reduction:.2f} kg CO2.",
                    transport_mode=mode,
                    estimated_co2_reduction_kg=co2_reduction,
                    estimated_time_difference_minutes=time_diff,
                    difficulty_level=difficulty,
                    impact_score=impact,
                    category="mode_switch",
                ))
        
        return recommendations
    
    def _recommend_timing_optimization(
        self,
        distance_km: float,
        transport_mode: str,
        time_of_day: int,
    ) -> List[Recommendation]:
        """Generate timing-based recommendations."""
        recommendations = []
        
        current_time_factor = self._get_congestion_factor(time_of_day)
        
        # Check if travel outside peak hours would help
        if current_time_factor > 1.2:
            recommendations.append(Recommendation(
                title="Travel During Off-Peak Hours",
                description="Traveling during off-peak hours reduces congestion "
                           "and emissions. Try traveling earlier or later.",
                transport_mode=transport_mode,
                estimated_co2_reduction_kg=distance_km * 0.05,
                estimated_time_difference_minutes=-15,
                difficulty_level="easy",
                impact_score=65,
                category="timing",
            ))
        
        return recommendations
    
    def _recommend_behavior_changes(
        self,
        distance_km: float,
        transport_mode: str,
        passengers: int,
    ) -> List[Recommendation]:
        """Generate behavior change recommendations."""
        recommendations = []
        
        # Carpooling recommendation
        if transport_mode == "car" and passengers < 3:
            recommendations.append(Recommendation(
                title="Organize a Carpool",
                description="Share your ride with colleagues or friends. "
                           "Even 2-person carpools reduce per-person emissions by 50%.",
                transport_mode=transport_mode,
                estimated_co2_reduction_kg=(distance_km * 0.21) / 2,
                estimated_time_difference_minutes=0,
                difficulty_level="medium",
                impact_score=70,
                category="behavior",
            ))
        
        # Remote work recommendation
        if distance_km > 20:
            recommendations.append(Recommendation(
                title="Work from Home (1-2 Days/Week)",
                description="Remote work eliminates commute emissions on those days. "
                           f"Potential annual saving: {distance_km * 0.21 * 250 / 4:.0f} kg CO2.",
                transport_mode=transport_mode,
                estimated_co2_reduction_kg=(distance_km * 0.21) * 250 / (52 * 5),
                estimated_time_difference_minutes=-distance_km / 10 * 60,
                difficulty_level="hard",
                impact_score=80,
                category="behavior",
            ))
        
        return recommendations
    
    @staticmethod
    def _assess_mode_switch_difficulty(
        current_mode: str,
        target_mode: str,
        time_difference_minutes: float,
    ) -> str:
        """Assess difficulty of switching transport modes."""
        if time_difference_minutes > 30:
            return "hard"
        elif time_difference_minutes > 15:
            return "medium"
        else:
            return "easy"
    
    @staticmethod
    def _calculate_recommendation_impact(
        co2_reduction_kg: float,
        time_difference_minutes: float,
        difficulty_level: str,
    ) -> float:
        """
        Calculate overall impact score for a recommendation (0-100).
        Higher score = more impactful and feasible.
        """
        # CO2 reduction component (0-50)
        co2_impact = min((co2_reduction_kg / 5) * 50, 50)
        
        # Time component (0-30) - negative for longer times
        time_impact = max(0, 30 - abs(time_difference_minutes) * 2)
        
        # Difficulty component (0-20) - higher for easier changes
        difficulty_bonus = {
            "easy": 20,
            "medium": 10,
            "hard": 5,
        }.get(difficulty_level, 10)
        
        return min(co2_impact + time_impact + difficulty_bonus, 100)
    
    @staticmethod
    def _get_congestion_factor(time_of_day: int) -> float:
        """Get congestion factor for time of day."""
        peak_hours = [7, 8, 9, 17, 18, 19]
        
        if time_of_day in peak_hours:
            return 1.5
        elif time_of_day in [6, 10, 16, 20]:
            return 1.2
        else:
            return 1.0
    
    @staticmethod
    def _filter_by_preferences(
        recommendations: List[Recommendation],
        preferences: Dict,
    ) -> List[Recommendation]:
        """Filter recommendations based on user preferences."""
        if not preferences:
            return recommendations
        
        max_time_increase = preferences.get("max_time_increase_minutes", float('inf'))
        excluded_modes = preferences.get("excluded_modes", [])
        min_impact = preferences.get("min_impact_score", 0)
        
        filtered = []
        for rec in recommendations:
            if (rec.estimated_time_difference_minutes <= max_time_increase and
                rec.transport_mode not in excluded_modes and
                rec.impact_score >= min_impact):
                filtered.append(rec)
        
        return filtered
