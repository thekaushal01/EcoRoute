"""
Carbon Calculation Module

Calculate carbon emissions for different transport modes and routes.
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass

from .utils import get_transport_mode_properties, haversine_distance


@dataclass
class EmissionResult:
    """Data class for emission calculation results."""
    transport_mode: str
    distance_km: float
    co2_kg: float
    co2_g: float
    energy_used_kwh: float
    emission_category: str


class CarbonCalculator:
    """
    Calculate carbon emissions for various transport modes and routes.
    """
    
    # Emission categories thresholds (in kg CO2)
    EMISSION_THRESHOLDS = {
        "very_low": 0.5,
        "low": 2.0,
        "medium": 5.0,
        "high": 10.0,
        "very_high": float('inf'),
    }
    
    def __init__(self):
        """Initialize the CarbonCalculator."""
        self.calculation_history = []
    
    def calculate_emissions(
        self,
        distance_km: float,
        transport_mode: str,
        passengers: int = 1,
    ) -> EmissionResult:
        """
        Calculate carbon emissions for a trip.
        
        Args:
            distance_km: Distance traveled in kilometers
            transport_mode: Type of transport (car, bus, bicycle, etc.)
            passengers: Number of passengers (for shared transport)
        
        Returns:
            EmissionResult object with calculation details
        """
        mode_props = get_transport_mode_properties(transport_mode)
        
        # Base CO2 calculation
        co2_per_km = mode_props["co2_per_km"]
        total_co2_kg = distance_km * co2_per_km
        
        # Adjust for passengers (spread emissions across passengers)
        if passengers > 1 and transport_mode not in ["bicycle", "walking"]:
            total_co2_kg = total_co2_kg / passengers
        
        # Calculate energy used
        energy_used_kwh = self._calculate_energy(
            distance_km, transport_mode, mode_props
        )
        
        # Determine emission category
        emission_category = self._categorize_emissions(total_co2_kg)
        
        result = EmissionResult(
            transport_mode=transport_mode,
            distance_km=distance_km,
            co2_kg=total_co2_kg,
            co2_g=total_co2_kg * 1000,
            energy_used_kwh=energy_used_kwh,
            emission_category=emission_category,
        )
        
        self.calculation_history.append(result)
        return result
    
    def compare_transport_modes(
        self,
        distance_km: float,
        passengers: int = 1,
    ) -> Dict[str, EmissionResult]:
        """
        Compare emissions across all transport modes for a given distance.
        
        Args:
            distance_km: Distance to travel
            passengers: Number of passengers
        
        Returns:
            Dictionary mapping transport modes to EmissionResult objects
        """
        modes = ["car", "bus", "bicycle", "walking", "electric_car", "train"]
        results = {}
        
        for mode in modes:
            results[mode] = self.calculate_emissions(
                distance_km, mode, passengers
            )
        
        return results
    
    def calculate_route_emissions(
        self,
        route_coordinates: List[Tuple[float, float]],
        transport_mode: str,
        passengers: int = 1,
    ) -> Dict:
        """
        Calculate emissions for a complex route with multiple waypoints.
        
        Args:
            route_coordinates: List of (latitude, longitude) tuples
            transport_mode: Type of transport
            passengers: Number of passengers
        
        Returns:
            Dictionary with route emission details
        """
        total_distance = 0.0
        segments = []
        
        for i in range(len(route_coordinates) - 1):
            lat1, lon1 = route_coordinates[i]
            lat2, lon2 = route_coordinates[i + 1]
            
            segment_distance = haversine_distance(lat1, lon1, lat2, lon2)
            total_distance += segment_distance
            
            segments.append({
                "from": route_coordinates[i],
                "to": route_coordinates[i + 1],
                "distance_km": segment_distance,
            })
        
        emission_result = self.calculate_emissions(
            total_distance, transport_mode, passengers
        )
        
        return {
            "total_distance_km": total_distance,
            "total_co2_kg": emission_result.co2_kg,
            "total_co2_g": emission_result.co2_g,
            "segments": segments,
            "transport_mode": transport_mode,
            "passengers": passengers,
            "energy_used_kwh": emission_result.energy_used_kwh,
        }
    
    def calculate_annual_emissions(
        self,
        daily_distance_km: float,
        transport_mode: str,
        work_days_per_year: int = 250,
        passengers: int = 1,
    ) -> Dict[str, float]:
        """
        Calculate estimated annual emissions.
        
        Args:
            daily_distance_km: Daily commute distance
            transport_mode: Type of transport
            work_days_per_year: Number of work days per year
            passengers: Number of passengers
        
        Returns:
            Dictionary with annual emission statistics
        """
        annual_distance = daily_distance_km * work_days_per_year
        
        emission_result = self.calculate_emissions(
            annual_distance, transport_mode, passengers
        )
        
        return {
            "transport_mode": transport_mode,
            "daily_distance_km": daily_distance_km,
            "annual_distance_km": annual_distance,
            "annual_co2_kg": emission_result.co2_kg,
            "annual_co2_tonnes": emission_result.co2_kg / 1000,
            "monthly_co2_kg": emission_result.co2_kg / 12,
            "daily_co2_kg": emission_result.co2_kg / work_days_per_year,
        }
    
    def get_calculation_history(self) -> List[EmissionResult]:
        """Get all calculation history."""
        return self.calculation_history.copy()
    
    def clear_history(self) -> None:
        """Clear calculation history."""
        self.calculation_history.clear()
    
    @staticmethod
    def _calculate_energy(
        distance_km: float,
        transport_mode: str,
        mode_props: Dict
    ) -> float:
        """Calculate energy used for a trip."""
        efficiency = mode_props["efficiency"]
        
        # Base energy calculation (simplified)
        if transport_mode == "electric_car":
            return (distance_km / 5) / efficiency  # 5 km per kWh average
        elif transport_mode == "car":
            return (distance_km / 12) / efficiency  # 12 km per liter, convert to kWh equivalent
        elif transport_mode == "bus":
            return (distance_km / 3) / efficiency  # Per passenger equivalent
        else:
            return 0.0
    
    @staticmethod
    def _categorize_emissions(co2_kg: float) -> str:
        """Categorize emissions based on amount."""
        for category, threshold in CarbonCalculator.EMISSION_THRESHOLDS.items():
            if co2_kg <= threshold:
                return category
        return "very_high"
