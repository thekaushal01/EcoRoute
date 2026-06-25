# EcoRoute

A production-ready machine learning application for sustainable transportation route optimization and carbon footprint analysis.

## 🌍 Features

- **Route Prediction**: ML-powered route optimization based on sustainability metrics
- **Carbon Calculation**: Accurate carbon emissions calculation for different transport modes
- **Sustainability Scoring**: Comprehensive scoring system for route sustainability
- **AI Recommendations**: Intelligent recommendations for eco-friendly route alternatives
- **Interactive Dashboard**: Streamlit-based web interface for real-time analysis

## 📋 Project Structure

```
EcoRoute/
├── app/
│   ├── backend/
│   │   ├── prediction.py          # Route prediction models
│   │   ├── carbon_calc.py          # Carbon emissions calculations
│   │   ├── sustainability_score.py  # Sustainability scoring engine
│   │   ├── ai_recommendations.py    # AI-powered recommendations
│   │   ├── utils.py                # Utility functions
│   │   └── __init__.py
│   ├── frontend/
│   │   └── streamlit_app.py        # Streamlit UI
│   └── __init__.py
├── main.py                         # Application entry point
├── requirements.txt                # Project dependencies
├── README.md                       
└── .gitignore                    
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/thekaushal01/EcoRoute.git
   cd EcoRoute
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv

   # On Windows:
   venv\Scripts\activate

   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

```bash
streamlit run main.py
```

The application will be available at `http://localhost:8501`

## 🔧 Backend Modules

### Prediction Module (`prediction.py`)
- Trains and manages ML models for route prediction
- Supports multiple algorithms (Random Forest, Gradient Boosting)
- Provides cross-validation and model evaluation

### Carbon Calculation (`carbon_calc.py`)
- Calculates carbon emissions based on:
  - Distance traveled
  - Transport mode (car, bus, bicycle, etc.)
  - Vehicle type and fuel consumption
  - Route terrain and conditions

### Sustainability Scoring (`sustainability_score.py`)
- Comprehensive scoring system (0-100 scale)
- Factors: emissions, energy efficiency, congestion impact
- Weighted scoring algorithm

### AI Recommendations (`ai_recommendations.py`)
- Generates eco-friendly route alternatives
- Proposes transport mode switching
- Suggests time-based optimizations

## 📊 Usage Example

```python
from app.backend.prediction import RoutePredictor
from app.backend.carbon_calc import CarbonCalculator
from app.backend.sustainability_score import SustainabilityScorer

# Initialize modules
predictor = RoutePredictor()
calculator = CarbonCalculator()
scorer = SustainabilityScorer()

# Make predictions
route_data = predictor.predict(start_point, end_point)

# Calculate emissions
emissions = calculator.calculate(route_data, transport_mode='car')

# Score sustainability
score = scorer.calculate(route_data)
```

## 🤖 Machine Learning

The project uses scikit-learn for ML operations:
- **Data Preprocessing**: Normalization, encoding, feature scaling
- **Model Training**: Ensemble methods and cross-validation
- **Predictions**: Real-time route optimization
- **Evaluation**: Metrics for model performance tracking

## 📁 Configuration

Create a `.env` file in the root directory for environment variables:

```
DEBUG=False
LOG_LEVEL=INFO
MODEL_PATH=./models
```

## 🧪 Testing

Run tests with:
```bash
pytest tests/
```

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request


## 🙏 Acknowledgments

- Built with Streamlit for the frontend
- Powered by scikit-learn for ML
- Inspired by sustainable transportation initiatives
