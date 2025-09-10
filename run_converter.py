#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSV to SQL Converter - Simple Usage
"""

import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from csv_to_sql_converter import CSVToSQLConverter


def main():
    """Simple converter interface"""
    
    print("CSV to SQL Converter")
    print("=" * 30)
    
    converter = CSVToSQLConverter()
    
    # Get CSV file path
    csv_file = input("Enter CSV file path: ").strip()
    
    if not os.path.exists(csv_file):
        print(f"Error: File not found: {csv_file}")
        return
    
    # Get table name (optional)
    print("\nAvailable tables: Item, Symbol, Image, Item_has_Symbol")
    table_name = input("Enter table name (or press Enter for auto-detection): ").strip()
    if not table_name:
        table_name = None
    
    # Get output file (optional)
    output_file = input("Enter output file path (or press Enter to display in console): ").strip()
    if not output_file:
        output_file = None
    
    # Convert
    converter.convert_csv_to_sql(csv_file, table_name, output_file)


if __name__ == "__main__":
    main()

