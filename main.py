"""
EcoRoute Main Entry Point

Run this file to start the Streamlit application.
Usage: streamlit run main.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import streamlit as st

# Import and run the frontend
from app.frontend.streamlit_app import main

if __name__ == "__main__":
    main()
