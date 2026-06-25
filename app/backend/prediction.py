"""
Route Prediction Module

ML-powered route prediction and optimization using scikit-learn.
"""

import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Tuple, Any
import joblib
import os

from .utils import haversine_distance, normalize_features, scale_features


class RoutePredictor:
    """
    Machine learning model for predicting optimal routes and their characteristics.
    """
    
    def __init__(self, model_type: str = "random_forest"):
        """
        Initialize the RoutePredictor.
        
        Args:
            model_type: Type of model to use ('random_forest' or 'gradient_boosting')
        """
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = [
            "distance", "time_of_day", "congestion_level", 
            "elevation_change", "weather_condition"
        ]
        
        self._initialize_model()
    
    def _initialize_model(self) -> None:
        """Initialize the ML model."""
        if self.model_type == "random_forest":
            self.model = RandomForestRegressor(
                n_estimators=100,
                max_depth=15,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1,
            )
        elif self.model_type == "gradient_boosting":
            self.model = GradientBoostingRegressor(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=5,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
            )
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
    
    def train(
        self,
        X: np.ndarray,
        y: np.ndarray,
        test_size: float = 0.2,
        cv_folds: int = 5
    ) -> Dict[str, Any]:
        """
        Train the route prediction model.
        
        Args:
            X: Feature matrix
            y: Target variable (e.g., travel time, emissions)
            test_size: Proportion of data for testing
            cv_folds: Number of cross-validation folds
        
        Returns:
            Training results dictionary
        """
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        train_score = self.model.score(X_train_scaled, y_train)
        test_score = self.model.score(X_test_scaled, y_test)
        
        # Cross-validation
        cv_scores = cross_val_score(
            self.model, X_train_scaled, y_train, cv=cv_folds
        )
        
        self.is_trained = True
        
        return {
            "train_r2": train_score,
            "test_r2": test_score,
            "cv_mean": cv_scores.mean(),
            "cv_std": cv_scores.std(),
            "n_samples": len(X),
        }
    
    def predict(self, features: np.ndarray) -> np.ndarray:
        """
        Predict route characteristics.
        
        Args:
            features: Feature array
        
        Returns:
            Predictions
        """
        if not self.is_trained:
            raise RuntimeError("Model not trained. Call train() first.")
        
        features_scaled = self.scaler.transform(features)
        return self.model.predict(features_scaled)
    
    def predict_route_time(
        self,
        start_lat: float,
        start_lon: float,
        end_lat: float,
        end_lon: float,
        time_of_day: int,
        congestion_level: float = 0.5,
    ) -> Dict[str, float]:
        """
        Predict travel time for a specific route.
        
        Args:
            start_lat, start_lon: Starting coordinates
            end_lat, end_lon: Ending coordinates
            time_of_day: Hour of day (0-23)
            congestion_level: Congestion level (0-1)
        
        Returns:
            Prediction result dictionary
        """
        distance = haversine_distance(start_lat, start_lon, end_lat, end_lon)
        
        features = np.array([
            [distance, time_of_day, congestion_level, 0.5, 0.3]
        ])
        
        predicted_time = self.predict(features)[0]
        
        return {
            "distance_km": distance,
            "predicted_time_minutes": predicted_time,
            "average_speed_kmh": (distance / predicted_time) * 60,
        }
    
    def get_feature_importance(self) -> Dict[str, float]:
        """
        Get feature importance scores.
        
        Returns:
            Dictionary mapping feature names to importance scores
        """
        if not self.is_trained:
            raise RuntimeError("Model not trained.")
        
        importances = self.model.feature_importances_
        return dict(zip(self.feature_names, importances))
    
    def save_model(self, filepath: str) -> None:
        """Save the trained model to disk."""
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        joblib.dump({
            "model": self.model,
            "scaler": self.scaler,
            "model_type": self.model_type,
        }, filepath)
    
    def load_model(self, filepath: str) -> None:
        """Load a trained model from disk."""
        data = joblib.load(filepath)
        self.model = data["model"]
        self.scaler = data["scaler"]
        self.model_type = data["model_type"]
        self.is_trained = True
