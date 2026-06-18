import os
from dotenv import load_dotenv

load_dotenv()

# Mistral settings
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
MISTRAL_MODEL = "mistral-large-latest"
MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"

# Agent settings
DEFAULT_MIN_SCORE = 50
DEFAULT_MAX_JOBS = 10
MAX_RESUME_CHARS = 4000   # trim long resumes before sending to API
