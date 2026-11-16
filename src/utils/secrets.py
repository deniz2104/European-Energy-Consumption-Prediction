import os
from dotenv import load_dotenv

load_dotenv()

ENTSOE_API_KEY = os.environ["ENTSOE_API_KEY"]
REST_COUNTRIES_API_KEY = os.environ["REST_COUNTRIES_API_KEY"]