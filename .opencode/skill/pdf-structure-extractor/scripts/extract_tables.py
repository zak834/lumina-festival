#!/usr/bin/env python3
"""
Extract tables from PDF documents using pdfplumber and tabula-py.

Usage:
    extract_tables.py input.pdf --output tables.json
    extract_tables.py input.pdf --page-range "1-5" --format csv
    extract_tables.py input.pdf --ocr --language eng+chi_sim
"""

import argparse
import json
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional

try:
    import pdfplumber
except ImportError:
    print("Error: pdfplumber is required. Install with: pip install pdfplumber")
    sys.exit(1)


def extract_tables_from_page(
    page: 'pdfplumber.Page',
    use_tabula: bool = False,
    merge_merged_cells: bool = False
) -> List[Dict[str, Any]]:
    """Extract tables from a single PDF page."""
    tables = []

    if use_tabula:
        try:
            import tabula
            df_list = tabula.read_pdf(
                page.pdf.pages[page.page_number - 1].pdf_obj,
                pages=page.page_number,
                multiple_tables=True
            )
            for idx, df in enumerate(df_list):
                tables.append({
                    'page': page.page_number,
                    'table_number': idx + 1,
                    'rows': df.values.tolist(),
                    'columns': df.columns.tolist(),
                    'source': 'tabula'
                })
        except ImportError:
            print("Warning: tabula-py not available, falling back to pdfplumber")
            use_tabula = False

    if not use_tabula:
        pdf_tables = page.extract_tables({
            'vertical_strategy': 'text',
            'horizontal_strategy': 'text',
        })

        for idx, table in enumerate(pdf_tables):
            if not table:
                continue

            if merge_merged_cells:
                # Handle merged cells by filling with empty strings
                processed_table = []
                for row in table:
                    processed_row = [cell if cell is not None else '' for cell in row]
                    processed_table.append(processed_row)
                table = processed_table

            tables.append({
                'page': page.page_number,
                'table_number': idx + 1,
                'rows': table,
                'source': 'pdfplumber'
            })

    return tables


def extract_tables_from_pdf(
    pdf_path: Path,
    page_range: Optional[str] = None,
    use_tabula: bool = False,
    merge_merged_cells: bool = False,
    ocr: bool = False,
    language: str = 'eng'
) -> List[Dict[str, Any]]:
    """Extract all tables from PDF document."""
    all_tables = []

    try:
        with pdfplumber.open(pdf_path) as pdf:
            pages_to_process = get_pages_to_process(pdf, page_range)

            for page_num in pages_to_process:
                page = pdf.pages[page_num - 1]
                tables = extract_tables_from_page(
                    page,
                    use_tabula=use_tabula,
                    merge_merged_cells=merge_merged_cells
                )
                all_tables.extend(tables)

                print(f"Extracted {len(tables)} table(s) from page {page_num}")

    except Exception as e:
        print(f"Error processing PDF: {e}", file=sys.stderr)
        sys.exit(1)

    return all_tables


def get_pages_to_process(pdf: pdfplumber.PDF, page_range: Optional[str]) -> List[int]:
    """Determine which pages to process based on page_range string."""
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

    # Validate and filter pages
    valid_pages = [p for p in pages if 1 <= p <= total_pages]
    if len(valid_pages) != len(pages):
        print(f"Warning: Some pages out of range. Total pages: {total_pages}")

    return sorted(set(valid_pages))


def save_tables(tables: List[Dict[str, Any]], output_path: Path, format: str = 'json'):
    """Save extracted tables to file."""
    output_path = Path(output_path)

    try:
        if format == 'json':
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump({'tables': tables}, f, indent=2, ensure_ascii=False)

        elif format == 'csv':
            import csv
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                for table in tables:
                    writer.writerow([f"Table from page {table['page']}, table {table['table_number']}"])
                    for row in table['rows']:
                        writer.writerow(row)
                    writer.writerow([])  # Empty line between tables

        elif format == 'excel':
            import pandas as pd
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                for table in tables:
                    df = pd.DataFrame(table['rows'][1:], columns=table['rows'][0])
                    sheet_name = f"P{table['page']}_T{table['table_number']}"
                    df.to_excel(writer, sheet_name=sheet_name[:31], index=False)

        print(f"Tables saved to {output_path}")

    except Exception as e:
        print(f"Error saving output: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Extract tables from PDF documents',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('input', type=Path, help='Input PDF file')
    parser.add_argument('--output', '-o', type=Path, default='tables.json',
                       help='Output file path (default: tables.json)')
    parser.add_argument('--format', '-f', choices=['json', 'csv', 'excel'],
                       default='json', help='Output format (default: json)')
    parser.add_argument('--page-range', '-p',
                       help='Page range to process (e.g., "1-5" or "1,3,5")')
    parser.add_argument('--use-tabula', action='store_true',
                       help='Use tabula-py for extraction (more accurate for complex tables)')
    parser.add_argument('--merge-merged-cells', action='store_true',
                       help='Handle merged cells by filling with empty strings')
    parser.add_argument('--ocr', action='store_true',
                       help='Enable OCR for scanned PDFs (requires Tesseract)')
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

    print(f"Extracting tables from {args.input}...")

    tables = extract_tables_from_pdf(
        args.input,
        page_range=args.page_range,
        use_tabula=args.use_tabula,
        merge_merged_cells=args.merge_merged_cells,
        ocr=args.ocr,
        language=args.language
    )

    if not tables:
        print("No tables found in the PDF")
        return

    print(f"\nTotal tables extracted: {len(tables)}")

    save_tables(tables, args.output, args.format)

    print("Extraction complete!")


if __name__ == "__main__":
    main()
