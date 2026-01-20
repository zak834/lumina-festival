#!/usr/bin/env python3
"""
Comprehensive structured data extraction from PDF documents.

Combines table, form, and text extraction for complete document analysis.

Usage:
    structured_data_extractor.py input.pdf --output data.json
    structured_data_extractor.py input.pdf --extract-tables --extract-forms
    structured_data_extractor.py input.pdf --page-range "1-5" --format yaml
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
from importlib import import_module


def extract_tables(
    pdf_path: Path,
    page_range: Optional[str] = None,
    use_tabula: bool = False,
    ocr: bool = False,
    language: str = 'eng'
) -> List[Dict[str, Any]]:
    """Extract tables from PDF using pdfplumber."""
    try:
        pdfplumber = import_module('pdfplumber')
    except ImportError:
        print("Warning: pdfplumber not available, skipping table extraction")
        return []

    tables = []

    def get_pages_to_process(pdf, page_range: Optional[str]) -> List[int]:
        total_pages = len(pdf.pages)
        if not page_range or page_range.lower() == 'all':
            return list(range(1, total_pages + 1))

        pages = []
        for part in page_range.split(','):
            part = part.strip()
            if '-' in part:
                start, end = map(int, part.split('-'))
                pages.extend(range(start, end + 1))
            else:
                pages.append(int(part))

        valid_pages = sorted(set([p for p in pages if 1 <= p <= total_pages]))
        return valid_pages

    try:
        with pdfplumber.open(pdf_path) as pdf:
            pages_to_process = get_pages_to_process(pdf, page_range)

            for page_num in pages_to_process:
                page = pdf.pages[page_num - 1]
                pdf_tables = page.extract_tables({
                    'vertical_strategy': 'text',
                    'horizontal_strategy': 'text',
                })

                for idx, table in enumerate(pdf_tables):
                    if not table:
                        continue

                    tables.append({
                        'page': page_num,
                        'table_number': idx + 1,
                        'rows': table,
                        'source': 'pdfplumber'
                    })

                print(f"Extracted {len(pdf_tables)} table(s) from page {page_num}")

    except Exception as e:
        print(f"Warning: Error extracting tables: {e}", file=sys.stderr)

    return tables


def extract_text(
    pdf_path: Path,
    page_range: Optional[str] = None,
    preserve_layout: bool = False,
    ocr: bool = False,
    language: str = 'eng'
) -> Dict[str, Any]:
    """Extract text from PDF using pdfplumber."""
    try:
        pdfplumber = import_module('pdfplumber')
    except ImportError:
        print("Warning: pdfplumber not available, skipping text extraction")
        return {'pages': []}

    result = {'pages': []}

    def get_pages_to_process(pdf, page_range: Optional[str]) -> List[int]:
        total_pages = len(pdf.pages)
        if not page_range or page_range.lower() == 'all':
            return list(range(1, total_pages + 1))

        pages = []
        for part in page_range.split(','):
            part = part.strip()
            if '-' in part:
                start, end = map(int, part.split('-'))
                pages.extend(range(start, end + 1))
            else:
                pages.append(int(part))

        valid_pages = sorted(set([p for p in pages if 1 <= p <= total_pages]))
        return valid_pages

    try:
        with pdfplumber.open(pdf_path) as pdf:
            pages_to_process = get_pages_to_process(pdf, page_range)

            for page_num in pages_to_process:
                page = pdf.pages[page_num - 1]

                page_data = {
                    'page_number': page_num,
                    'text': page.extract_text() or ""
                }

                if preserve_layout:
                    words = page.extract_words()
                    page_data['words'] = [{
                        'text': word['text'],
                        'x0': word['x0'],
                        'y0': word['top'],
                        'x1': word['x1'],
                        'y1': word['bottom'],
                    } for word in words]

                result['pages'].append(page_data)

                print(f"Extracted text from page {page_num}")

    except Exception as e:
        print(f"Warning: Error extracting text: {e}", file=sys.stderr)

    return result


def extract_forms(
    pdf_path: Path,
    include_empty: bool = False
) -> List[Dict[str, Any]]:
    """Extract form fields from PDF using PyPDF2."""
    try:
        PdfReader = import_module('PyPDF2').PdfReader
    except ImportError:
        print("Warning: PyPDF2 not available, skipping form extraction")
        return []

    fields = []

    try:
        with open(pdf_path, 'rb') as f:
            pdf_reader = PdfReader(f)

            if pdf_reader.get_fields():
                for field_name, field in pdf_reader.get_fields().items():
                    field_value = getattr(field, '/V', None)

                    if not include_empty and not field_value:
                        continue

                    field_type = str(getattr(field, '/FT', ''))
                    type_mapping = {
                        '/Btn': 'button',
                        '/Tx': 'text',
                        '/Ch': 'choice',
                        '/Sig': 'signature',
                    }

                    field_data = {
                        'name': field_name,
                        'value': str(field_value) if field_value else '',
                        'type': type_mapping.get(field_type, 'unknown'),
                    }

                    if hasattr(field, '/Rect') and field['/Rect']:
                        rect = field['/Rect']
                        field_data['bbox'] = [
                            float(rect[0]),
                            float(rect[1]),
                            float(rect[2]),
                            float(rect[3])
                        ]

                    fields.append(field_data)

    except Exception as e:
        print(f"Warning: Error extracting forms: {e}", file=sys.stderr)

    return fields


def extract_metadata(pdf_path: Path) -> Dict[str, Any]:
    """Extract PDF metadata."""
    try:
        pdfplumber = import_module('pdfplumber')
        with pdfplumber.open(pdf_path) as pdf:
            if pdf.metadata:
                return {
                    'title': pdf.metadata.get('Title', ''),
                    'author': pdf.metadata.get('Author', ''),
                    'subject': pdf.metadata.get('Subject', ''),
                    'creator': pdf.metadata.get('Creator', ''),
                    'producer': pdf.metadata.get('Producer', ''),
                    'creation_date': pdf.metadata.get('CreationDate', ''),
                    'modification_date': pdf.metadata.get('ModDate', ''),
                }
    except Exception as e:
        print(f"Warning: Error extracting metadata: {e}", file=sys.stderr)

    return {}


def extract_all_data(
    pdf_path: Path,
    extract_tables_flag: bool = True,
    extract_forms_flag: bool = True,
    extract_text_flag: bool = True,
    page_range: Optional[str] = None,
    preserve_layout: bool = False,
    include_empty_forms: bool = False,
    use_tabula: bool = False,
    ocr: bool = False,
    language: str = 'eng'
) -> Dict[str, Any]:
    """Extract all requested data types from PDF."""
    result = {
        'metadata': extract_metadata(pdf_path),
    }

    print(f"Processing PDF: {pdf_path}\n")

    if extract_text_flag:
        print("Extracting text...")
        result['text'] = extract_text(
            pdf_path,
            page_range=page_range,
            preserve_layout=preserve_layout,
            ocr=ocr,
            language=language
        )
        print()

    if extract_tables_flag:
        print("Extracting tables...")
        result['tables'] = extract_tables(
            pdf_path,
            page_range=page_range,
            use_tabula=use_tabula,
            ocr=ocr,
            language=language
        )
        print()

    if extract_forms_flag:
        print("Extracting form fields...")
        result['forms'] = extract_forms(
            pdf_path,
            include_empty=include_empty_forms
        )
        print()

    return result


def save_data(data: Dict[str, Any], output_path: Path, format: str = 'json'):
    """Save extracted data to file."""
    output_path = Path(output_path)

    try:
        if format == 'json':
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

        elif format == 'yaml':
            try:
                import yaml
                with open(output_path, 'w', encoding='utf-8') as f:
                    yaml.dump(data, f, allow_unicode=True, default_flow_style=False)
            except ImportError:
                print("Error: PyYAML is required for YAML output. Install with: pip install pyyaml")
                sys.exit(1)

        elif format == 'csv':
            import csv
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Data Type', 'Key', 'Value'])

                for key, value in data.items():
                    if key == 'tables' and value:
                        for table in value:
                            writer.writerow(['Table', f"Page {table['page']}", f"{len(table['rows'])} rows"])
                    elif key == 'forms' and value:
                        for field in value:
                            writer.writerow(['Form', field['name'], field['value']])
                    elif key == 'text' and value.get('pages'):
                        writer.writerow(['Text', 'Pages', len(value['pages'])])

        print(f"Data saved to {output_path}")

    except Exception as e:
        print(f"Error saving output: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Comprehensive structured data extraction from PDF documents',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('input', type=Path, help='Input PDF file')
    parser.add_argument('--output', '-o', type=Path, default='extracted_data.json',
                       help='Output file path (default: extracted_data.json)')
    parser.add_argument('--format', '-f', choices=['json', 'yaml', 'csv'],
                       default='json', help='Output format (default: json)')
    parser.add_argument('--page-range', '-p',
                       help='Page range to process (e.g., "1-5" or "1,3,5")')
    parser.add_argument('--extract-tables', action='store_true', default=True,
                       help='Extract tables (default: True)')
    parser.add_argument('--extract-forms', action='store_true', default=True,
                       help='Extract form fields (default: True)')
    parser.add_argument('--extract-text', action='store_true', default=True,
                       help='Extract text (default: True)')
    parser.add_argument('--preserve-layout', action='store_true',
                       help='Preserve visual layout in text extraction')
    parser.add_argument('--include-empty-forms', action='store_true',
                       help='Include empty form fields')
    parser.add_argument('--use-tabula', action='store_true',
                       help='Use tabula-py for table extraction')
    parser.add_argument('--ocr', action='store_true',
                       help='Enable OCR for scanned PDFs')
    parser.add_argument('--language', '-l', default='eng',
                       help='OCR language(s) (e.g., "eng+chi_sim")')

    args = parser.parse_args()

    # Validate input
    if not args.input.exists():
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    if args.input.suffix.lower() != '.pdf':
        print(f"Error: Input file must be a PDF", file=sys.stderr)
        sys.exit(1)

    data = extract_all_data(
        args.input,
        extract_tables_flag=args.extract_tables,
        extract_forms_flag=args.extract_forms,
        extract_text_flag=args.extract_text,
        page_range=args.page_range,
        preserve_layout=args.preserve_layout,
        include_empty_forms=args.include_empty_forms,
        use_tabula=args.use_tabula,
        ocr=args.ocr,
        language=args.language
    )

    # Print summary
    print("\n" + "="*50)
    print("EXTRACTION SUMMARY")
    print("="*50)

    if args.extract_text:
        pages = data.get('text', {}).get('pages', [])
        print(f"Text: {len(pages)} page(s) extracted")

    if args.extract_tables:
        tables = data.get('tables', [])
        print(f"Tables: {len(tables)} table(s) extracted")

    if args.extract_forms:
        forms = data.get('forms', [])
        print(f"Forms: {len(forms)} field(s) extracted")

    print("="*50 + "\n")

    save_data(data, args.output, args.format)

    print("Extraction complete!")


if __name__ == "__main__":
    main()
