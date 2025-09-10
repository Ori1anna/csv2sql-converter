# CSV to SQL Converter

A simple tool to convert CSV files to SQL INSERT statements for medical pantry database.

## Quick Start

```bash
python run_converter.py
```

## Supported Tables

- **Item** - Medical items with manufacturer, product name, dates, etc.
- **Symbol** - Symbol descriptions for medical items  
- **Image** - Image locations for medical items
- **Item_has_Symbol** - Relationship between items and symbols

## Usage

### Command Line
```bash
python run_converter.py
```

### Programming
```python
import sys
sys.path.append('src')
from csv_to_sql_converter import CSVToSQLConverter

converter = CSVToSQLConverter()
sql = converter.convert_csv_to_sql("your_file.csv", "Item", "output.sql")
```

## CSV Format

- UTF-8 encoding
- Comma or semicolon delimiters
- Column names must match database schema
- Date formats: YYYY-MM-DD, DD/MM/YYYY, MM/DD/YYYY

## Example Files

Check the `examples/` folder for sample CSV files.

## Requirements

- Python 3.6+
- No external dependencies
