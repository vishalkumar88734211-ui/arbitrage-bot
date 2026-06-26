"""
PythonAnywhere WSGI Configuration File.
This file is required to run FastAPI on PythonAnywhere.
"""
import sys
import os

# Add your project directory to the sys.path
project_home = '/home/YOUR_USERNAME/arbitrage-bot/backend'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Set environment variables for the application
# IMPORTANT: Replace these with your actual values or set them in PythonAnywhere's web app config
os.environ.setdefault('DELTA_API_KEY', 'your_delta_api_key')
os.environ.setdefault('DELTA_API_SECRET', 'your_delta_api_secret')
os.environ.setdefault('DELTA_BASE_URL', 'https://api.india.delta.exchange')

os.environ.setdefault('COINSWITCH_API_KEY', 'your_coinswitch_api_key')
os.environ.setdefault('COINSWITCH_API_SECRET', 'your_coinswitch_api_secret')
os.environ.setdefault('COINSWITCH_BASE_URL', 'https://coinswitch.co')

os.environ.setdefault('TELEGRAM_BOT_TOKEN', 'your_telegram_bot_token')
os.environ.setdefault('TELEGRAM_CHAT_ID', 'your_telegram_chat_id')

os.environ.setdefault('DATABASE_URL', 'sqlite+aiosqlite:///./arbitrage.db')
os.environ.setdefault('BACKEND_HOST', '0.0.0.0')
os.environ.setdefault('BACKEND_PORT', '8000')

# Import the FastAPI app
from app.main import app as application
