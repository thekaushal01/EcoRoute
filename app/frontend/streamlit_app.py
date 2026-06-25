'''
Streamlit Frontend for EcoRoute

'''

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# Import backend modules
from app.backend.prediction import RoutePredictor
from app.backend.carbon_calc import CarbonCalculator
from app.backend.sustainability_score import SustainabilityScorer
from app.backend.ai_recommendations import RecommendationEngine


# Page Configuration
st.set_page_config(
    page_title="EcoRoute - Sustainable Transport",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
    <style>
    body, .main {
        margin: 0 !important;
        padding: 0 !important;
    }
    h1 {
        margin-top: 0 !important;
        padding-top: 0 !important;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .eco-score {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    </style>
    """,
    unsafe_allow_html=True
)


def main():
    """Main application function."""
    
    # Initialize session state first
    if "predictor" not in st.session_state:
        st.session_state.predictor = RoutePredictor()
    if "calculator" not in st.session_state:
        st.session_state.calculator = CarbonCalculator()
    if "scorer" not in st.session_state:
        st.session_state.scorer = SustainabilityScorer()
    if "recommender" not in st.session_state:
        st.session_state.recommender = RecommendationEngine()
    
    # Header
    st.title("🌍 EcoRoute")
    st.markdown("*Sustainable Route Intelligence for Smarter Mobility*")
    
    # Navigation
    page = st.sidebar.radio(
        "Navigate to:",
        ["Dashboard", "Route Analysis", "Carbon Calculator", "Recommendations", "About"],
    )
    
    if page == "Dashboard":
        show_dashboard()
    elif page == "Route Analysis":
        show_route_analysis()
    elif page == "Carbon Calculator":
        show_carbon_calculator()
    elif page == "Recommendations":
        show_recommendations()
    elif page == "About":
        show_about()


def show_dashboard():
    """Display main dashboard."""
    
    st.header("Dashboard")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Total Routes Analyzed",
            value=len(st.session_state.calculator.get_calculation_history()),
            delta="This session",
        )
    
    with col2:
        total_co2 = sum(
            r.co2_kg for r in st.session_state.calculator.get_calculation_history()
        )
        st.metric(
            label="Total CO₂ Calculated",
            value=f"{total_co2:.2f} kg",
        )
    
    with col3:
        if st.session_state.scorer.get_score_history():
            avg_score = np.mean([s.overall_score for s in st.session_state.scorer.get_score_history()])
            st.metric(
                label="Average Sustainability",
                value=f"{avg_score:.1f}/100",
            )
        else:
            st.metric(
                label="Average Sustainability",
                value="--",
                delta="Analyze routes to see score",
            )
    
    st.divider()
    st.subheader("Transport Mode Comparison")
    
    distance = st.slider("Distance (km):", min_value=1, max_value=100, value=10)
    
    modes = ["car", "bus", "bicycle", "walking", "electric_car", "train"]
    comparison_data = []
    
    for mode in modes:
        emissions = st.session_state.calculator.calculate_emissions(
            distance, mode
        )
        comparison_data.append({
            "Transport Mode": mode.replace("_", " ").title(),
            "CO₂ (g)": emissions.co2_g,
            "Category": emissions.emission_category,
        })
    
    df = pd.DataFrame(comparison_data)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.bar_chart(df.set_index("Transport Mode")["CO₂ (g)"])
    
    with col2:
        st.dataframe(df, use_container_width=True)


def show_route_analysis():
    """Display route analysis page."""
    
    st.header("📍 Route Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Start Location")
        start_lat = st.number_input("Start Latitude:", value=40.7128, step=0.001)
        start_lon = st.number_input("Start Longitude:", value=-74.0060, step=0.001)
    
    with col2:
        st.subheader("End Location")
        end_lat = st.number_input("End Latitude:", value=40.7580, step=0.001)
        end_lon = st.number_input("End Longitude:", value=-73.9855, step=0.001)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        transport_mode = st.selectbox(
            "Transport Mode:",
            ["car", "bus", "bicycle", "walking", "electric_car", "train"],
        )
        time_of_day = st.slider("Time of Day:", min_value=0, max_value=23, value=12)
    
    with col2:
        passengers = st.number_input("Number of Passengers:", min_value=1, value=1)
        congestion = st.slider("Congestion Level:", min_value=0.0, max_value=1.0, value=0.5)
    
    if st.button("🔍 Analyze Route", use_container_width=True):
        with st.spinner("Analyzing route..."):
            # Calculate route metrics
            route_metrics = st.session_state.predictor.predict_route_time(
                start_lat, start_lon, end_lat, end_lon,
                time_of_day, congestion
            )
            
            emissions = st.session_state.calculator.calculate_emissions(
                route_metrics["distance_km"], transport_mode, passengers
            )
            
            score = st.session_state.scorer.calculate_route_score(
                route_metrics["distance_km"], transport_mode,
                route_metrics["predicted_time_minutes"], passengers=passengers
            )
            
            # Display results
            st.success("Route analysis complete!")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Distance", f"{route_metrics['distance_km']:.2f} km")
            with col2:
                st.metric("Time", f"{route_metrics['predicted_time_minutes']:.0f} min")
            with col3:
                st.metric("Avg Speed", f"{route_metrics['average_speed_kmh']:.1f} km/h")
            
            st.divider()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Emissions")
                st.metric("CO₂", f"{emissions.co2_kg:.3f} kg")
                st.metric("Category", emissions.emission_category.upper())
            
            with col2:
                st.subheader("Sustainability Score")
                st.metric("Overall", f"{score.overall_score:.1f}/100")
                st.metric("Rating", score.rating.upper())
            
            # Score breakdown
            st.subheader("Score Breakdown")
            breakdown_df = pd.DataFrame({
                "Component": list(score.breakdown.keys()),
                "Score": list(score.breakdown.values()),
            })
            st.bar_chart(breakdown_df.set_index("Component"))


def show_carbon_calculator():
    """Display carbon calculator page."""
    
    st.header("🔋 Carbon Emissions Calculator")
    
    tab1, tab2, tab3 = st.tabs(["Single Route", "Compare Modes", "Annual Impact"])
    
    with tab1:
        st.subheader("Calculate Emissions for a Single Route")
        
        col1, col2 = st.columns(2)
        with col1:
            distance = st.number_input("Distance (km):", min_value=0.1, value=10.0)
        with col2:
            mode = st.selectbox(
                "Transport Mode:",
                ["car", "bus", "bicycle", "walking", "electric_car", "train"],
                key="mode1"
            )
        
        passengers = st.number_input("Passengers:", min_value=1, value=1)
        
        if st.button("Calculate", use_container_width=True):
            result = st.session_state.calculator.calculate_emissions(
                distance, mode, passengers
            )
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("CO₂ (kg)", f"{result.co2_kg:.3f}")
            with col2:
                st.metric("CO₂ (g)", f"{result.co2_g:.0f}")
            with col3:
                st.metric("Category", result.emission_category)
            
            st.info(f"Energy used: {result.energy_used_kwh:.2f} kWh")
    
    with tab2:
        st.subheader("Compare All Transport Modes")
        
        distance = st.number_input("Distance (km):", min_value=0.1, value=10.0, key="dist2")
        
        if st.button("Compare All Modes", use_container_width=True):
            comparison = st.session_state.calculator.compare_transport_modes(distance)
            
            data = []
            for mode, result in comparison.items():
                data.append({
                    "Mode": mode.replace("_", " ").title(),
                    "CO₂ (g)": result.co2_g,
                    "CO₂ (kg)": result.co2_kg,
                    "Energy (kWh)": result.energy_used_kwh,
                })
            
            df = pd.DataFrame(data)
            
            st.bar_chart(df.set_index("Mode")["CO₂ (g)"])
            st.dataframe(df, use_container_width=True)
    
    with tab3:
        st.subheader("Annual Impact Projection")
        
        col1, col2 = st.columns(2)
        with col1:
            daily_distance = st.number_input("Daily Distance (km):", value=20.0, key="daily_dist")
        with col2:
            mode = st.selectbox("Transport Mode:", ["car", "bus", "electric_car"], key="annual_mode")
        
        if st.button("Calculate Annual Impact", use_container_width=True):
            annual = st.session_state.calculator.calculate_annual_emissions(
                daily_distance, mode
            )
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Annual Distance", f"{annual['annual_distance_km']:.0f} km")
                st.metric("Annual CO₂", f"{annual['annual_co2_tonnes']:.2f} tonnes")
            with col2:
                st.metric("Monthly CO₂", f"{annual['monthly_co2_kg']:.2f} kg")
                st.metric("Daily CO₂", f"{annual['daily_co2_kg']:.2f} kg")


def show_recommendations():
    """Display recommendations page."""
    
    st.header("💡 AI Recommendations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        distance = st.number_input("Current Route Distance (km):", value=15.0)
        current_mode = st.selectbox("Current Mode:", ["car", "bus", "train", "bicycle"])
    
    with col2:
        time_minutes = st.number_input("Travel Time (minutes):", value=30)
        time_of_day = st.slider("Time of Day:", 0, 23, 12)
    
    passengers = st.number_input("Passengers:", min_value=1, value=1)
    
    if st.button("🎯 Get Recommendations", use_container_width=True):
        with st.spinner("Generating recommendations..."):
            recommendations = st.session_state.recommender.generate_recommendations(
                distance, current_mode, time_minutes, time_of_day, passengers
            )
            
            if not recommendations:
                st.info("No recommendations available at this time.")
            else:
                for i, rec in enumerate(recommendations[:5], 1):
                    with st.expander(f"{i}. {rec.title} (Impact: {rec.impact_score:.0f}/100)"):
                        st.write(rec.description)
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric(
                                "CO₂ Reduction",
                                f"{rec.estimated_co2_reduction_kg:.2f} kg"
                            )
                        with col2:
                            time_diff = rec.estimated_time_difference_minutes
                            st.metric(
                                "Time Difference",
                                f"{abs(time_diff):.0f} min",
                                delta="longer" if time_diff > 0 else "shorter"
                            )
                        with col3:
                            st.metric("Difficulty", rec.difficulty_level.upper())
    
    st.divider()
    st.subheader("Annual Impact Analysis")
    
    col1, col2 = st.columns(2)
    with col1:
        current = st.selectbox("Current Transport:", ["car", "bus", "train"])
    with col2:
        recommended = st.selectbox("Recommended Transport:", ["bus", "bicycle", "train"])
    
    if st.button("Calculate Annual Impact", use_container_width=True):
        impact = st.session_state.recommender.estimate_annual_impact(
            current, 20.0, recommended
        )
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("CO₂ Reduction", f"{impact['co2_reduction_kg']:.0f} kg/year")
        with col2:
            st.metric("Reduction %", f"{impact['co2_reduction_percent']:.1f}%")
        with col3:
            st.metric("Trees Equivalent", f"{impact['trees_equivalent']:.0f}")


def show_about():
    """Display about page."""
    
    st.header("About EcoRoute")
    
    st.markdown("""
    ## 🌱 Our Mission
    
    EcoRoute is a machine learning-powered platform designed to help individuals and 
    organizations make more sustainable transportation choices. By analyzing routes, 
    calculating emissions, and providing intelligent recommendations, we empower users 
    to reduce their carbon footprint while maintaining their mobility.
    
    ## ✨ Features
    
    - **Route Analysis**: Comprehensive analysis of routes with time and distance predictions
    - **Carbon Calculator**: Accurate CO₂ emissions calculations for all transport modes
    - **Sustainability Scoring**: Complete assessment of route sustainability
    - **AI Recommendations**: Intelligent suggestions for eco-friendly alternatives
    - **Impact Tracking**: Monitor your environmental impact over time
    
    ## 🛠️ Technology Stack
    
    - **Frontend**: Streamlit for interactive web interface
    - **Backend**: Python with scikit-learn for ML models
    - **Data Processing**: Pandas, NumPy for data manipulation
    - **Models**: Random Forest and Gradient Boosting for predictions
    
    ## � Supported Transport Modes
    
    - 🚗 Car (conventional and electric)
    - 🚌 Bus
    - 🚂 Train
    - 🚴 Bicycle
    - 🚶 Walking
    
    ## 📈 Impact
    
    Every journey matters. By choosing sustainable transportation, you contribute to:
    - Reduced carbon emissions
    - Improved air quality
    - Better personal health
    - Sustainable communities
    
    ---
    
    **EcoRoute** - Making Sustainable Choices Easy
    
    Built with ❤️ for a sustainable future
    """)


if __name__ == "__main__":
    main()
