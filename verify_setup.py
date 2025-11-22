import sys
import os

# Add current directory to path
sys.path.append(os.getcwd())

print("Verifying imports...")
try:
    import streamlit
    import google.generativeai
    import dotenv
    import textstat
    import pandas
    import plotly
    from src.llm_client import LLMClient
    from src.agents import IdeaGenerator, ContentWriter, ContentEditor
    from src.utils import calculate_readability, estimate_uniqueness
    print("All imports successful!")
except Exception as e:
    print(f"Import failed: {e}")
    sys.exit(1)
