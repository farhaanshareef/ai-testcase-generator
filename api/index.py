# Vercel serverless function entry point
from flask import Flask
import sys
import os

# Add parent directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import the Flask app from the parent directory
from app import app

# Export the app for Vercel
# Vercel's Python runtime will automatically handle the WSGI application
application = app
