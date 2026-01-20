# PDF Libraries Guide

Complete guide for PDF parsing libraries used in the pdf-structure-extractor skill.

## Overview

This skill uses three main Python libraries for PDF processing:

1. **pdfplumber** - Primary library for text and table extraction
2. **PyPDF2** - Form field extraction and metadata
3. **tabula-py** - Advanced table extraction (optional)

## pdfplumber

### Purpose

- Text extraction with layout preservation
- Table extraction from native PDFs
- Character, word, and line-level extraction
- Image extraction

### Installation

```bash
pip install pdfplumber
```

### Key Features

#### Text Extraction

```python
import pdfplumber

with pdfplumber.open("document.pdf") as pdf:
    # Extract plain text from page
    page = pdf.pages[0]
    text = page.extract_text()

    # Extract text with layout
    words = page.extract_words()
    for word in words:
        print(word['text'], word['x0'], word['top'])

    # Extract text lines
    lines = page.extract_text_lines()
```

#### Table Extraction

```python
with pdfplumber.open("document.pdf") as pdf:
    page = pdf.pages[0]

    # Simple table extraction
    tables = page.extract_tables()

    # Advanced table extraction with strategies
    tables = page.extract_tables({
        'vertical_strategy': 'text',
        'horizontal_strategy': 'text',
    })

    # Custom edge detection
    tables = page.extract_tables({
        'vertical_strategy': 'lines',
        'horizontal_strategy': 'lines',
    })
```

#### Page Properties

```python
page.width      # Page width in points
page.height     # Page height in points
page.top        # Top coordinate
page.bottom     # Bottom coordinate
page.left       # Left coordinate
page.right      # Right coordinate
```

### Extraction Strategies

| Strategy | Description | Best For |
|----------|-------------|----------|
| `text` | Analyzes text positions | Simple tables with clear text columns |
| `lines` | Analyzes drawn lines | Tables with visible grid lines |
| `explicit` | Uses explicit coordinates | Precise control over table boundaries |

### Performance Tips

- Process specific pages only with page slicing
- Use `pdf.pages[0:5]` for first 5 pages
- Close PDF file with context manager (`with` statement)

## PyPDF2

### Purpose

- Extract PDF metadata
- Extract form fields from fillable PDFs
- Access form field values and types
- Basic PDF manipulation

### Installation

```bash
pip install PyPDF2
```

### Key Features

#### Metadata Extraction

```python
from PyPDF2 import PdfReader

with open("document.pdf", 'rb') as f:
    reader = PdfReader(f)

    # Basic metadata
    metadata = reader.metadata
    title = metadata.get('/Title')
    author = metadata.get('/Author')

    # Page count
    num_pages = len(reader.pages)
```

#### Form Field Extraction

```python
with open("document.pdf", 'rb') as f:
    reader = PdfReader(f)

    # Get all form fields
    fields = reader.get_fields()

    if fields:
        for field_name, field in fields.items():
            value = field.get('/V')
            field_type = field.get('/FT')

            print(f"Field: {field_name}")
            print(f"Value: {value}")
            print(f"Type: {field_type}")
```

#### Field Types

| Type | Description | Symbol |
|------|-------------|--------|
| Text | Single-line text input | `/Tx` |
| Button | Buttons, checkboxes, radio buttons | `/Btn` |
| Choice | Dropdown lists, combo boxes | `/Ch` |
| Signature | Digital signature fields | `/Sig` |

### Limitations

- Cannot extract text from scanned PDFs
- Limited table extraction capabilities
- Does not preserve visual layout well

## tabula-py

### Purpose

- Advanced table extraction from complex layouts
- Handles merged cells
- Better accuracy for scientific/technical tables

### Installation

```bash
pip install tabula-py
```

### Prerequisites

Requires Java JRE (Java Runtime Environment) installed.

### Key Features

```python
import tabula

# Extract all tables
dfs = tabula.read_pdf("document.pdf", pages="all", multiple_tables=True)

# Extract from specific pages
dfs = tabula.read_pdf("document.pdf", pages="1-3", multiple_tables=True)

# Convert to different formats
tabula.convert_into("document.pdf", "output.csv", output_format="csv")
```

### Advantages

- Better handling of complex tables
- Supports Excel output directly
- Can handle multi-page tables

### Limitations

- Requires Java runtime
- Slower than pdfplumber for simple tables
- May over-extract content in some cases

## OCR Integration

### Tesseract OCR

For scanned PDFs, use Tesseract OCR with pytesseract wrapper.

### Installation

```bash
# Install pytesseract
pip install pytesseract

# Install Tesseract OCR
# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
# Mac: brew install tesseract
# Linux: apt-get install tesseract-ocr
```

### Usage

```python
from pdf2image import convert_from_path
import pytesseract

# Convert PDF to images
images = convert_from_path("scanned.pdf", first_page=1, last_page=1)

# Extract text from image
text = pytesseract.image_to_string(images[0], lang='eng')
```

### Supported Languages

- `eng` - English
- `chi_sim` - Simplified Chinese
- `chi_tra` - Traditional Chinese
- `jpn` - Japanese
- `kor` - Korean
- Many more available

## Library Comparison

| Feature | pdfplumber | PyPDF2 | tabula-py |
|---------|-----------|--------|-----------|
| Text Extraction | Excellent | Basic | None |
| Table Extraction | Good | Poor | Excellent |
| Form Fields | None | Good | None |
| Metadata | Good | Good | None |
| Speed | Fast | Fast | Slow |
| Dependencies | Low | Low | Java |
| OCR Support | Via plugins | None | None |

## Common Patterns

### Extract Text and Tables Together

```python
import pdfplumber

with pdfplumber.open("document.pdf") as pdf:
    for page in pdf.pages:
        text = page.extract_text()
        tables = page.extract_tables()

        print(f"Page {page.page_number}")
        print(f"Text: {len(text)} characters")
        print(f"Tables: {len(tables)}")
```

### Handle Encrypted PDFs

```python
import pdfplumber

try:
    with pdfplumber.open("encrypted.pdf", password="secret") as pdf:
        text = pdf.pages[0].extract_text()
except pdfplumber.PasswordError:
    print("Incorrect password")
```

### Process Large PDFs Efficiently

```python
import pdfplumber

with pdfplumber.open("large.pdf") as pdf:
    # Process pages one at a time to save memory
    for i, page in enumerate(pdf.pages):
        text = page.extract_text()
        process_text(text)

        # Clear memory
        del page
```

## Error Handling

### Common Exceptions

| Exception | Cause | Solution |
|-----------|-------|----------|
| `pdfplumber.PasswordError` | PDF is encrypted | Provide correct password |
| `pdfplumber.PDFSyntaxError` | Corrupted PDF | Repair PDF with external tool |
| `PyPDF2.PdfReadError` | Invalid PDF format | Check file integrity |
| `tabula.errors.JavaNotFoundError` | Java not installed | Install Java JRE |

### Best Practices

1. Always use context managers (`with` statements)
2. Validate PDF file existence before processing
3. Handle exceptions gracefully
4. Process large PDFs in chunks
5. Test on sample pages before full extraction

## Additional Resources

- [pdfplumber Documentation](https://github.com/jsvine/pdfplumber)
- [PyPDF2 Documentation](https://pypdf2.readthedocs.io/)
- [tabula-py Documentation](https://tabula-py.readthedocs.io/)
- [Tesseract OCR Documentation](https://tesseract-ocr.github.io/)
