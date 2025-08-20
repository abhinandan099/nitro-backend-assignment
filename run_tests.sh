#!/bin/bash

# Script to run tests with coverage

echo "Running File Parser API Tests..."

# Install test dependencies if not already installed
pip install pytest pytest-asyncio pytest-cov httpx

# Run tests with coverage
pytest tests/ -v --cov=app --cov-report=html --cov-report=term-missing

echo "Tests completed. Coverage report generated in htmlcov/index.html"
