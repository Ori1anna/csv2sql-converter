#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSV to SQL Converter for Medical Pantry Database
Converts CSV data to SQL INSERT statements based on the database schema
"""

import csv
import os
import sys
from datetime import datetime
from typing import List, Dict, Any, Optional


class CSVToSQLConverter:
    """Main class for converting CSV data to SQL INSERT statements"""
    
    def __init__(self):
        """Initialize the converter with database schema information"""
        self.schema_info = {
            'Item': {
                'table_name': 'Item',
                'primary_key': 'idtable1',
                'columns': [
                    'idtable1', 'Manufacturer', 'Product Name', 'GTIN', 
                    'Barcode', 'Catalogue Number', 'Batch Code', 
                    'Manufacture date', 'Expiration Date'
                ],
                'data_types': {
                    'idtable1': 'INT',
                    'Manufacturer': 'VARCHAR(45)',
                    'Product Name': 'VARCHAR(45)',
                    'GTIN': 'INT',
                    'Barcode': 'INT',
                    'Catalogue Number': 'INT',
                    'Batch Code': 'VARCHAR(45)',
                    'Manufacture date': 'DATE',
                    'Expiration Date': 'DATE'
                }
            },
            'Symbol': {
                'table_name': 'Symbol',
                'primary_key': 'idSymbol',
                'columns': ['idSymbol', 'Discription'],
                'data_types': {
                    'idSymbol': 'INT',
                    'Discription': 'VARCHAR(45)'
                }
            },
            'Item_has_Symbol': {
                'table_name': 'Item_has_Symbol',
                'primary_key': ['Item_idtable1', 'Symbol_idSymbol'],
                'columns': ['Item_idtable1', 'Symbol_idSymbol'],
                'data_types': {
                    'Item_idtable1': 'INT',
                    'Symbol_idSymbol': 'INT'
                }
            },
            'Image': {
                'table_name': 'Image',
                'primary_key': 'idimage',
                'columns': ['idimage', 'Location', 'Item_idtable1'],
                'data_types': {
                    'idimage': 'INT',
                    'Location': 'VARCHAR(45)',
                    'Item_idtable1': 'INT'
                }
            }
        }
    
    def read_csv_file(self, file_path: str) -> List[Dict[str, str]]:
        """
        Read CSV file and return data as list of dictionaries
        
        Args:
            file_path (str): Path to the CSV file
            
        Returns:
            List[Dict[str, str]]: List of dictionaries containing CSV data
        """
        try:
            data = []
            with open(file_path, 'r', encoding='utf-8') as file:
                # Try to detect delimiter
                sample = file.read(1024)
                file.seek(0)
                sniffer = csv.Sniffer()
                delimiter = sniffer.sniff(sample).delimiter
                
                reader = csv.DictReader(file, delimiter=delimiter)
                for row in reader:
                    # Clean up the data - remove extra whitespace
                    cleaned_row = {key.strip(): value.strip() for key, value in row.items()}
                    data.append(cleaned_row)
            
            print(f"[OK] Successfully read CSV file: {file_path}")
            print(f"[Chart] Total rows read: {len(data)}")
            return data
            
        except FileNotFoundError:
            print(f"[Error] Error: File not found {file_path}")
            return []
        except Exception as e:
            print(f"[Error] Error reading CSV file: {str(e)}")
            return []
    
    def validate_data_type(self, value: str, data_type: str) -> Any:
        """
        Validate and convert data according to the specified data type
        
        Args:
            value (str): The value to validate
            data_type (str): The expected data type
            
        Returns:
            Any: Converted value or None if invalid
        """
        if not value or value.strip() == '':
            return None
            
        value = value.strip()
        
        try:
            if data_type.startswith('INT'):
                return int(value)
            elif data_type.startswith('VARCHAR'):
                return value
            elif data_type == 'DATE':
                # Try different date formats
                date_formats = ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d']
                for fmt in date_formats:
                    try:
                        return datetime.strptime(value, fmt).strftime('%Y-%m-%d')
                    except ValueError:
                        continue
                raise ValueError(f"Unable to parse date format: {value}")
            else:
                return value
        except ValueError as e:
            print(f"[Warning] Data type conversion warning: {value} -> {data_type}: {str(e)}")
            return None
    
    def generate_sql_insert(self, table_name: str, data: List[Dict[str, str]]) -> str:
        """
        Generate SQL INSERT statements for a specific table
        
        Args:
            table_name (str): Name of the table
            data (List[Dict[str, str]]): Data to insert
            
        Returns:
            str: SQL INSERT statements
        """
        if table_name not in self.schema_info:
            print(f"[Error] Error: Unknown table name '{table_name}'")
            return ""
        
        if not data:
            print(f"[Warning] Warning: Table '{table_name}' has no data")
            return ""
        
        schema = self.schema_info[table_name]
        sql_statements = []
        
        # Get column names from the first row of data
        if data:
            available_columns = list(data[0].keys())
            # Filter columns that exist in the schema
            valid_columns = [col for col in available_columns if col in schema['columns']]
            
            if not valid_columns:
                print(f"[Error] Error: Column names in CSV file do not match schema for table '{table_name}'")
                return ""
            
            # Generate INSERT statements
            for row in data:
                values = []
                columns = []
                
                for col in valid_columns:
                    if col in row:
                        value = self.validate_data_type(row[col], schema['data_types'].get(col, 'VARCHAR(45)'))
                        if value is not None:
                            columns.append(col)
                            if isinstance(value, str):
                                # Escape single quotes in strings
                                escaped_value = value.replace("'", "''")
                                values.append(f"'{escaped_value}'")
                            else:
                                values.append(str(value))
                
                if columns and values:
                    columns_str = ', '.join(columns)
                    values_str = ', '.join(values)
                    sql = f"INSERT INTO {table_name} ({columns_str}) VALUES ({values_str});"
                    sql_statements.append(sql)
        
        return '\n'.join(sql_statements)
    
    def auto_detect_table(self, csv_data: List[Dict[str, str]]) -> Optional[str]:
        """
        Automatically detect which table the CSV data belongs to based on column names
        
        Args:
            csv_data (List[Dict[str, str]]): CSV data to analyze
            
        Returns:
            Optional[str]: Detected table name or None
        """
        if not csv_data:
            return None
        
        csv_columns = set(csv_data[0].keys())
        
        # Check each table's schema
        for table_name, schema in self.schema_info.items():
            schema_columns = set(schema['columns'])
            # Check if most columns match
            common_columns = csv_columns.intersection(schema_columns)
            if len(common_columns) >= len(csv_columns) * 0.5:  # At least 50% match
                return table_name
        
        return None
    
    def convert_csv_to_sql(self, csv_file_path: str, table_name: str = None, output_file: str = None) -> str:
        """
        Main function to convert CSV to SQL
        
        Args:
            csv_file_path (str): Path to the CSV file
            table_name (str, optional): Target table name. If None, will auto-detect
            output_file (str, optional): Output file path. If None, will print to console
            
        Returns:
            str: Generated SQL statements
        """
        print("[Rocket] Starting CSV to SQL conversion...")
        print("=" * 50)
        
        # Read CSV data
        csv_data = self.read_csv_file(csv_file_path)
        if not csv_data:
            return ""
        
        # Auto-detect table if not specified
        if not table_name:
            table_name = self.auto_detect_table(csv_data)
            if table_name:
                print(f"[Search] Auto-detected table name: {table_name}")
            else:
                print("[Error] Unable to auto-detect table name, please specify manually")
                print("Available table names:")
                for name in self.schema_info.keys():
                    print(f"  - {name}")
                return ""
        
        # Generate SQL
        sql_statements = self.generate_sql_insert(table_name, csv_data)
        
        if not sql_statements:
            print("[Error] No SQL statements generated")
            return ""
        
        # Output results
        if output_file:
            try:
                # Ensure output directory exists
                output_dir = os.path.dirname(output_file)
                if output_dir and not os.path.exists(output_dir):
                    os.makedirs(output_dir, exist_ok=True)
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(f"-- SQL INSERT statements for table '{table_name}'\n")
                    f.write(f"-- Generated from: {csv_file_path}\n")
                    f.write(f"-- Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                    f.write(sql_statements)
                print(f"[OK] SQL statements saved to: {output_file}")
            except Exception as e:
                print(f"[Error] Error saving file: {str(e)}")
                # Try to save to outputs directory as fallback
                try:
                    fallback_path = os.path.join("outputs", os.path.basename(output_file))
                    os.makedirs("outputs", exist_ok=True)
                    with open(fallback_path, 'w', encoding='utf-8') as f:
                        f.write(f"-- SQL INSERT statements for table '{table_name}'\n")
                        f.write(f"-- Generated from: {csv_file_path}\n")
                        f.write(f"-- Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                        f.write(sql_statements)
                    print(f"[OK] SQL statements saved to fallback location: {fallback_path}")
                except Exception as fallback_e:
                    print(f"[Error] Fallback save also failed: {str(fallback_e)}")
        else:
            print(f"\n[Document] Generated SQL statements (Table: {table_name}):")
            print("-" * 50)
            print(sql_statements)
        
        print(f"\n[OK] Conversion completed! Generated {len(sql_statements.split(';')) - 1} INSERT statements")
        return sql_statements


def main():
    """Main function for command line usage"""
    print("[Medical] Medical Pantry Database CSV to SQL Converter")
    print("=" * 50)
    
    converter = CSVToSQLConverter()
    
    # Get input from user
    csv_file = input("Please enter CSV file path: ").strip()
    
    if not os.path.exists(csv_file):
        print(f"❌ File does not exist: {csv_file}")
        return
    
    # Ask for table name
    print("\nAvailable table names:")
    for i, table_name in enumerate(converter.schema_info.keys(), 1):
        print(f"  {i}. {table_name}")
    
    table_choice = input("\nPlease select table name (enter number or table name directly, leave empty for auto-detection): ").strip()
    
    table_name = None
    if table_choice.isdigit():
        table_names = list(converter.schema_info.keys())
        if 1 <= int(table_choice) <= len(table_names):
            table_name = table_names[int(table_choice) - 1]
    elif table_choice:
        table_name = table_choice
    
    # Ask for output file
    output_file = input("\nOutput file path (leave empty to display in console): ").strip()
    if not output_file:
        output_file = None
    
    # Convert
    converter.convert_csv_to_sql(csv_file, table_name, output_file)


if __name__ == "__main__":
    main()
