#!/usr/bin/env python3
"""
Script to generate sample files for testing the API
"""

import csv
import pandas as pd
import os
from pathlib import Path

def create_sample_files():
    """Create sample files for testing"""
    
    # Create sample_files directory
    sample_dir = Path("sample_files")
    sample_dir.mkdir(exist_ok=True)
    
    # Create sample CSV
    csv_data = [
        ["name", "age", "city", "salary"],
        ["John Doe", 25, "New York", 50000],
        ["Jane Smith", 30, "Los Angeles", 60000],
        ["Bob Johnson", 35, "Chicago", 55000],
        ["Alice Brown", 28, "Houston", 52000],
        ["Charlie Wilson", 32, "Phoenix", 58000]
    ]
    
    with open(sample_dir / "employees.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(csv_data)
    
    # Create sample Excel
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Headphones"],
        "price": [999.99, 29.99, 79.99, 299.99, 149.99],
        "category": ["Electronics", "Accessories", "Accessories", "Electronics", "Audio"],
        "in_stock": [True, True, False, True, True]
    })
    
    df.to_excel(sample_dir / "products.xlsx", index=False)
    
    # Create sample text file (will be unsupported)
    with open(sample_dir / "readme.txt", "w") as f:
        f.write("This is a sample text file.\n")
        f.write("It contains some text content.\n")
        f.write("This file type is not supported for parsing.\n")
    
    print("Sample files created in 'sample_files' directory:")
    print("- employees.csv")
    print("- products.xlsx") 
    print("- readme.txt")

if __name__ == "__main__":
    create_sample_files()
