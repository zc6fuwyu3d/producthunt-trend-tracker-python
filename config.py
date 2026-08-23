# Configuration file
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SCRAPERAPI_KEY = os.getenv('SCRAPERAPI_KEY')
    COUNTRY = os.getenv('COUNTRY', 'US')
    RENDER = os.getenv('RENDER', 'false').lower() == 'true'
    PREMIUM = os.getenv('PREMIUM', 'false').lower() == 'true'
    ULTRA_PREMIUM = os.getenv('ULTRA_PREMIUM', 'false').lower() == 'true'
