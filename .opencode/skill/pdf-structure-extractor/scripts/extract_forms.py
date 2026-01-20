#!/usr/bin/env python3
"""
Extract form fields from fillable PDF documents.

Usage:
    extract_forms.py input.pdf --output forms.json
    extract_forms.py input.pdf --include-empty --format csv
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional

try:
    from PyPDF2 import PdfReader
except ImportError:
    print("Error: PyPDF2 is required. Install with: pip install PyPDF2")
    sys.exit(1)


def extract_form_fields(
    pdf_reader: PdfReader,
    include_empty: bool = False,
    flatten_structure: bool = False
) -> List[Dict[str, Any]]:
    """Extract form fields from PDF."""
    fields = []

    try:
        if pdf_reader.get_fields():
            for field_name, field in pdf_reader.get_fields().items():
                field_value = getattr(field, '/V', None)
                field_type = get_field_type(field)

                # Skip empty fields if not requested
                if not include_empty and not field_value:
                    continue

                field_data = {
                    'name': field_name,
                    'value': str(field_value) if field_value else '',
                    'type': field_type,
                }

                # Add additional field properties
                if hasattr(field, '/T'):
                    field_data['field_name'] = str(field['/T'])
                if hasattr(field, '/TU'):
                    field_data['tooltip'] = str(field['/TU'])

                # Add bounding box if available
                if hasattr(field, '/Rect'):
                    rect = field['/Rect']
                    if rect:
                        field_data['bbox'] = [
                            float(rect[0]),
                            float(rect[1]),
                            float(rect[2]),
                            float(rect[3])
                        ]

                # Get page number
                if hasattr(field, '/P'):
                    page_ref = field['/P']
                    if page_ref:
                        # Find the page number from the reference
                        for page_num, page in enumerate(pdf_reader.pages):
                            if page.indirect_reference == page_ref:
                                field_data['page'] = page_num + 1
                                break

                fields.append(field_data)

    except Exception as e:
        print(f"Warning: Error extracting form fields: {e}", file=sys.stderr)

    return fields


def get_field_type(field) -> str:
    """Determine the type of a form field."""
    field_type = getattr(field, '/FT', '')

    if field_type is None:
        return 'unknown'

    # Field types from PDF specification
    type_mapping = {
        '/Btn': 'button',
        '/Tx': 'text',
        '/Ch': 'choice',
        '/Sig': 'signature',
    }

    field_type_str = str(field_type)
    if field_type_str in type_mapping:
        return type_mapping[field_type_str]

    # Check for checkboxes and radio buttons
    if hasattr(field, '/Ff') and field['/Ff']:
        flags = int(field['/Ff'])
        if flags & 65536:  # Radio button flag
            return 'radio'
        elif flags & 32768:  # Pushbutton flag
            return 'pushbutton'
        else:
            return 'checkbox'

    return 'unknown'


def extract_form_data(
    pdf_path: Path,
    include_empty: bool = False,
    flatten_structure: bool = False
) -> Dict[str, Any]:
    """Extract complete form data from PDF."""
    result = {
        'fields': [],
        'metadata': {}
    }

    try:
        with open(pdf_path, 'rb') as f:
            pdf_reader = PdfReader(f)

            # Extract metadata
            if pdf_reader.metadata:
                result['metadata'] = {
                    'title': pdf_reader.metadata.get('/Title', ''),
                    'author': pdf_reader.metadata.get('/Author', ''),
                    'subject': pdf_reader.metadata.get('/Subject', ''),
                    'creator': pdf_reader.metadata.get('/Creator', ''),
                    'producer': pdf_reader.metadata.get('/Producer', ''),
                    'creation_date': pdf_reader.metadata.get('/CreationDate', ''),
                    'modification_date': pdf_reader.metadata.get('/ModDate', ''),
                }

            # Extract form fields
            fields = extract_form_fields(
                pdf_reader,
                include_empty=include_empty,
                flatten_structure=flatten_structure
            )
            result['fields'] = fields

            # Add field count
            result['total_fields'] = len(fields)
            result['filled_fields'] = sum(1 for f in fields if f['value'])

    except Exception as e:
        print(f"Error processing PDF: {e}", file=sys.stderr)
        sys.exit(1)

    return result


def save_form_data(data: Dict[str, Any], output_path: Path, format: str = 'json'):
    """Save form data to file."""
    output_path = Path(output_path)

    try:
        if format == 'json':
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

        elif format == 'csv':
            import csv
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Field Name', 'Value', 'Type', 'Page'])
                for field in data['fields']:
                    writer.writerow([
                        field.get('name', ''),
                        field.get('value', ''),
                        field.get('type', ''),
                        field.get('page', '')
                    ])

        elif format == 'yaml':
            import yaml
            with open(output_path, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, allow_unicode=True, default_flow_style=False)

        print(f"Form data saved to {output_path}")

    except Exception as e:
        print(f"Error saving output: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Extract form fields from fillable PDF documents',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('input', type=Path, help='Input PDF file')
    parser.add_argument('--output', '-o', type=Path, default='forms.json',
                       help='Output file path (default: forms.json)')
    parser.add_argument('--format', '-f', choices=['json', 'csv', 'yaml'],
                       default='json', help='Output format (default: json)')
    parser.add_argument('--include-empty', action='store_true',
                       help='Include fields with no value')
    parser.add_argument('--flatten-structure', action='store_true',
                       help='Simplify field hierarchy')

    args = parser.parse_args()

    # Validate input
    if not args.input.exists():
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    if args.input.suffix.lower() != '.pdf':
        print(f"Error: Input file must be a PDF", file=sys.stderr)
        sys.exit(1)

    print(f"Extracting form fields from {args.input}...")

    data = extract_form_data(
        args.input,
        include_empty=args.include_empty,
        flatten_structure=args.flatten_structure
    )

    if not data['fields']:
        print("No form fields found in the PDF")
        print("This may be a non-fillable PDF or the fields may be in a different format")
        return

    print(f"\nTotal fields found: {data['total_fields']}")
    print(f"Filled fields: {data['filled_fields']}")

    save_form_data(data, args.output, args.format)

    print("Extraction complete!")


if __name__ == "__main__":
    main()
