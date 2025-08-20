#!/usr/bin/env python3
"""
Script to run Celery worker
Usage: python run_celery.py
"""

import os
import sys
from app.celery_app import celery_app

if __name__ == "__main__":
    # Add current directory to Python path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    # Run celery worker
    celery_app.start([
        'worker',
        '--loglevel=info',
        '--concurrency=2'
    ])
