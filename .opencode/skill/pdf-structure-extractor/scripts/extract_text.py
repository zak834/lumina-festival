#!/usr/bin/env python3
"""
Extract text from PDF documents with layout preservation.

Usage:
    extract_text.py input.pdf --output text.json
    extract_text.py input.pdf --preserve-layout --extract-fonts
    extract_text.py input.pdf --page-range "1-10" --format txt
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional

try:
    import pdfplumber
except ImportError:
    print("Error: pdfplumber is required. Install with: pip install pdfplumber")
    sys.exit(1)


def extract_text_from_page(
    page: 'pdfplumber.Page',
    preserve_layout: bool = False,
    extract_fonts: bool = False
) -> Dict[str, Any]:
    """Extract text and layout information from a single page."""
    page_data = {
        'page_number': page.page_number,
        'width': page.width,
        'height': page.height,
    }

    if preserve_layout:
        # Extract text with position information
        words = page.extract_words()
        page_data['words'] = [{
            'text': word['text'],
            'x0': word['x0'],
            'y0': word['top'],
            'x1': word['x1'],
            'y1': word['bottom'],
        } for word in words]

        # Extract lines with position
        lines = page.extract_text_lines()
        page_data['lines'] = [{
            'text': line['text'],
            'x0': line['x0'],
            'y0': line['top'],
            'x1': line['x1'],
            'y1': line['bottom'],
        } for line in lines]

        # Extract characters with position (for precise layout)
        chars = page.chars
        page_data['characters'] = [{
            'text': char['text'],
            'x0': char['x0'],
            'y0': char['top'],
            'x1': char['x1'],
            'y1': char['bottom'],
        } for char in chars]
    else:
        # Simple text extraction
        page_data['text'] = page.extract_text() or ""

    if extract_fonts:
        # Extract font information
        fonts = page.extract_text(extra_attrs=['fontname', 'size'])
        if fonts:
            page_data['font_info'] = fonts

    return page_data


def extract_text_from_pdf(
    pdf_path: Path,
    page_range: Optional[str] = None,
    preserve_layout: bool = False,
    extract_fonts: bool = False,
    ocr: bool = False,
    language: str = 'eng'
) -> Dict[str, Any]:
    """Extract text from entire PDF document."""
    result = {
        'pages': [],
        'metadata': {}
    }

    try:
        with pdfplumber.open(pdf_path) as pdf:
            # Extract metadata
            if pdf.metadata:
                result['metadata'] = {
                    'title': pdf.metadata.get('Title', ''),
                    'author': pdf.metadata.get('Author', ''),
                    'subject': pdf.metadata.get('Subject', ''),
                    'creator': pdf.metadata.get('Creator', ''),
                    'producer': pdf.metadata.get('Producer', ''),
                    'creation_date': pdf.metadata.get('CreationDate', ''),
                    'modification_date': pdf.metadata.get('ModDate', ''),
                }

            pages_to_process = get_pages_to_process(pdf, page_range)

            for page_num in pages_to_process:
                page = pdf.pages[page_num - 1]
                page_data = extract_text_from_page(
                    page,
                    preserve_layout=preserve_layout,
                    extract_fonts=extract_fonts
                )
                result['pages'].append(page_data)

                print(f"Extracted text from page {page_num}")

    except Exception as e:
        print(f"Error processing PDF: {e}", file=sys.stderr)
        sys.exit(1)

    return result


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


def save_text(data: Dict[str, Any], output_path: Path, format: str = 'json'):
    """Save extracted text to file."""
    output_path = Path(output_path)

    try:
        if format == 'json':
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

        elif format == 'txt':
            with open(output_path, 'w', encoding='utf-8') as f:
                for page in data['pages']:
                    f.write(f"=== Page {page['page_number']} ===\n")
                    if 'text' in page:
                        f.write(page['text'] + '\n')
                    elif 'lines' in page:
                        for line in page['lines']:
                            f.write(line['text'] + '\n')
                    f.write('\n')

        elif format == 'markdown':
            with open(output_path, 'w', encoding='utf-8') as f:
                if data.get('metadata', {}).get('title'):
                    f.write(f"# {data['metadata']['title']}\n\n")

                for page in data['pages']:
                    f.write(f"\n## Page {page['page_number']}\n\n")
                    if 'text' in page:
                        f.write(page['text'] + '\n')
                    elif 'lines' in page:
                        for line in page['lines']:
                            f.write(line['text'] + '\n')

        print(f"Text saved to {output_path}")

    except Exception as e:
        print(f"Error saving output: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Extract text from PDF documents',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('input', type=Path, help='Input PDF file')
    parser.add_argument('--output', '-o', type=Path, default='text.json',
                       help='Output file path (default: text.json)')
    parser.add_argument('--format', '-f', choices=['json', 'txt', 'markdown'],
                       default='json', help='Output format (default: json)')
    parser.add_argument('--page-range', '-p',
                       help='Page range to process (e.g., "1-5" or "1,3,5")')
    parser.add_argument('--preserve-layout', action='store_true',
                       help='Preserve visual layout with position information')
    parser.add_argument('--extract-fonts', action='store_true',
                       help='Include font information in output')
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

    print(f"Extracting text from {args.input}...")

    data = extract_text_from_pdf(
        args.input,
        page_range=args.page_range,
        preserve_layout=args.preserve_layout,
        extract_fonts=args.extract_fonts,
        ocr=args.ocr,
        language=args.language
    )

    print(f"\nTotal pages extracted: {len(data['pages'])}")

    save_text(data, args.output, args.format)

    print("Extraction complete!")


if __name__ == "__main__":
    main()
