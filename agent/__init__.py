import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from tools.schemas import ALL_TOOLS

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3-flash")