---
name: pdf-structure-extractor
description: Extract structured data from PDF documents including tables, form fields, and text content. Use when processing PDF files for table data extraction, form field extraction from fillable PDFs, text extraction with structured layout preservation, invoice/receipt data extraction, and document content analysis. Works with scanned PDFs (requires OCR) and native PDFs.
---

# PDF Structure Extractor

## Overview

Extract structured data from PDF documents including tables, form fields, and text with preserved layout. Supports native PDFs and scanned documents with OCR integration.

## Quick Start

### Extract Tables

```bash
python scripts/extract_tables.py input.pdf --output tables.json
```

### Extract Text

```bash
python scripts/extract_text.py input.pdf --output text.json
```

### Extract Form Fields

```bash
python scripts/extract_forms.py input.pdf --output forms.json
```

## Extraction Tasks

### 1. Table Extraction

Extract tables from PDF pages and convert to structured data formats.

**When to use:**
- Financial reports with multiple tables
- Scientific papers with data tables
- Inventory lists or price lists
- Any document with tabular data

**Script:** `scripts/extract_tables.py`

**Output format:**
```json
{
  "tables": [
    {
      "page": 1,
      "rows": [
        ["Header1", "Header2", "Header3"],
        ["Data1", "Data2", "Data3"]
      ],
      "bbox": [x1, y1, x2, y2]
    }
  ]
}
```

**Options:**
- `--page-range`: Extract from specific pages (e.g., "1-3" or "1,3,5")
- `--format`: Output format (json, csv, excel)
- `--merge-merged-cells`: Handle merged table cells

### 2. Text Extraction

Extract text with preserved layout and structure.

**When to use:**
- Document summarization
- Content analysis
- Full-text indexing
- Text-based processing

**Script:** `scripts/extract_text.py`

**Output format:**
```json
{
  "pages": [
    {
      "page_number": 1,
      "text": "Page content...",
      "layout": {
        "paragraphs": [...],
        "lines": [...],
        "font_info": [...]
      }
    }
  ]
}
```

**Options:**
- `--preserve-layout`: Maintain visual layout
- `--extract-fonts`: Include font information
- `--page-range`: Extract from specific pages

### 3. Form Field Extraction

Extract fillable form fields from PDF forms.

**When to use:**
- Application forms
- Survey responses
- Data entry PDFs
- Government forms

**Script:** `scripts/extract_forms.py`

**Output format:**
```json
{
  "fields": [
    {
      "name": "fieldName",
      "value": "fieldValue",
      "type": "text|checkbox|signature",
      "bbox": [x1, y1, x2, y2]
    }
  ]
}
```

**Options:**
- `--include-empty`: Include fields with no value
- `--flatten-structure`: Simplify field hierarchy

### 4. Structured Data Extraction (Comprehensive)

Extract multiple data types in one operation.

**When to use:**
- Complex documents with mixed content
- Invoice/receipt processing
- Reports requiring multiple data types
- Batch processing multiple PDFs

**Script:** `scripts/structured_data_extractor.py`

**Output format:**
```json
{
  "metadata": {
    "title": "Document Title",
    "author": "Author Name",
    "creation_date": "2024-01-01"
  },
  "tables": [...],
  "forms": [...],
  "text": {...}
}
```

**Options:**
- `--extract-tables`: Include table extraction
- `--extract-forms`: Include form field extraction
- `--extract-text`: Include text extraction
- `--output-format`: Combined output format (json, yaml, csv)

## OCR Support

For scanned PDFs, OCR is automatically applied when needed.

**Requirements:**
- Tesseract OCR installed
- Tesseract language data for document language

**Usage:**
```bash
python scripts/extract_tables.py scanned.pdf --ocr --language eng+chi_sim
```

**Languages:**
- `eng`: English
- `chi_sim`: Simplified Chinese
- `chi_tra`: Traditional Chinese
- Multiple languages supported (e.g., `eng+chi_sim`)

## Common Use Cases

### Invoice Extraction

```bash
python scripts/structured_data_extractor.py invoice.pdf \
  --extract-tables --extract-text \
  --output-format json
```

### Survey Response Collection

```bash
python scripts/extract_forms.py survey_responses.pdf \
  --include-empty --output csv
```

### Financial Report Analysis

```bash
python scripts/extract_tables.py financial_report.pdf \
  --page-range "1-10" --output excel
```

### Document Content Analysis

```bash
python scripts/extract_text.py document.pdf \
  --preserve-layout --extract-fonts
```

## Advanced Options

### Page Selection

- `--page-range "1-5"`: Pages 1 through 5
- `--page-range "1,3,5"`: Pages 1, 3, and 5
- `--page-range "all"`: All pages (default)

### Output Formats

- `json`: JSON format (default)
- `csv`: CSV format for tabular data
- `excel`: Excel workbook (.xlsx)
- `yaml`: YAML format

### Quality Control

- `--validate`: Validate extracted data
- `--confidence-threshold`: Minimum confidence for OCR (0.0-1.0)
- `--merge-similar-tables`: Combine similar tables across pages

## Error Handling

Scripts handle common issues:

- **Encrypted PDFs**: Prompt for password or skip
- **Corrupted pages**: Log error and continue with next page
- **OCR failures**: Fallback to native text extraction
- **Empty tables**: Filter out unless `--include-empty` specified

## Dependencies

Required Python packages:
- `pdfplumber`: PDF text and table extraction
- `tabula-py`: Advanced table extraction
- `PyPDF2`: PDF metadata and form fields
- `Pillow`: Image processing for OCR
- `pytesseract`: OCR interface

Install via:
```bash
pip install pdfplumber tabula-py PyPDF2 Pillow pytesseract
```

For OCR, install Tesseract separately:
- **Windows**: Download from https://github.com/UB-Mannheim/tesseract/wiki
- **Mac**: `brew install tesseract`
- **Linux**: `apt-get install tesseract-ocr`

## Troubleshooting

See [references/troubleshooting.md](references/troubleshooting.md) for:
- Common errors and solutions
- OCR quality improvement tips
- Performance optimization
- Handling complex layouts

## References

### scripts/

**extract_tables.py**: Extract tabular data using pdfplumber and tabula-py
**extract_text.py**: Extract text with layout preservation using pdfplumber
**extract_forms.py**: Extract form fields from fillable PDFs using PyPDF2
**structured_data_extractor.py**: Comprehensive extraction combining all methods

### references/

**pdf_libraries_guide.md**: Detailed guide for PDF parsing libraries
**extraction_patterns.md**: Patterns for common document types (invoices, reports, forms)
**troubleshooting.md**: Common issues and solutions

## Best Practices

1. **Analyze document structure first**: Preview PDF to understand layout
2. **Choose appropriate extraction method**: Tables vs. text vs. forms
3. **Test on sample pages**: Extract from 1-2 pages before full document
4. **Validate output**: Check extracted data for accuracy
5. **Handle exceptions**: Script continues on error, check logs
6. **Optimize for performance**: Use `--page-range` for large documents
