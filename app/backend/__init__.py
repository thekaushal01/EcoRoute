"""
Backend Module

Core ML and calculation modules for EcoRoute.
"""

from .prediction import RoutePredictor
from .carbon_calc import CarbonCalculator
from .sustainability_score import SustainabilityScorer
from .ai_recommendations import RecommendationEngine

__all__ = [
    "RoutePredictor",
    "CarbonCalculator",
    "SustainabilityScorer",
    "RecommendationEngine",
]
