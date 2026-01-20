# Troubleshooting Guide

Common issues, errors, and solutions for PDF data extraction.

## Table of Contents

- [Installation Issues](#installation-issues)
- [Common Extraction Errors](#common-extraction-errors)
- [Layout-Specific Problems](#layout-specific-problems)
- [OCR Quality Issues](#ocr-quality-issues)
- [Performance Optimization](#performance-optimization)
- [Memory Issues](#memory-issues)
- [Format-Specific Issues](#format-specific-issues)

## Installation Issues

### pdfplumber Installation Fails

**Error:** `pip install pdfplumber` fails with compilation errors

**Cause:** Missing system dependencies

**Solution:**

```bash
# Ubuntu/Debian
sudo apt-get install python3-dev libjpeg-dev zlib1g-dev

# macOS
brew install libjpeg zlib

# Windows
Install Visual C++ Build Tools from Microsoft
```

### PyPDF2 Import Error

**Error:** `ModuleNotFoundError: No module named 'PyPDF2'`

**Solution:**

```bash
pip install PyPDF2
```

**Alternative:** Use `pypdf` (PyPDF2 successor)

```bash
pip install pypdf
```

### tabula-py Java Not Found

**Error:** `tabula.errors.JavaNotFoundError: java is not installed`

**Solution:**

1. Install Java JRE (Java Runtime Environment)
2. Verify installation:

```bash
java -version
```

3. If using conda:

```bash
conda install -c conda-forge tabula-py
```

### Tesseract OCR Not Found

**Error:** `pytesseract.TesseractNotFoundError: tesseract is not installed`

**Solution:**

**Windows:**
1. Download from https://github.com/UB-Mannheim/tesseract/wiki
2. Add to PATH or specify path in code:

```python
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

## Common Extraction Errors

### "No tables found in the PDF"

**Cause:** PDF doesn't contain recognizable tables

**Solutions:**

1. **Verify table structure:**
   ```bash
   # Extract text first to see structure
   python scripts/extract_text.py document.pdf --preserve-layout
   ```

2. **Try different extraction strategy:**
   ```bash
   # Use tabula-py instead
   python scripts/extract_tables.py document.pdf --use-tabula
   ```

3. **Check if text-based tables:**
   ```bash
   # Text extraction with layout preservation
   python scripts/extract_text.py document.pdf --preserve-layout
   ```

4. **Enable OCR for scanned documents:**
   ```bash
   python scripts/extract_tables.py document.pdf --ocr
   ```

### "Password required"

**Error:** `pdfplumber.PasswordError: PDF file is encrypted`

**Solution:**

If you know the password:

```python
import pdfplumber
with pdfplumber.open("document.pdf", password="secret") as pdf:
    text = pdf.pages[0].extract_text()
```

If you don't know the password:
- Contact the document owner
- Use password recovery tools (legal use only)

### "Corrupted PDF" or "Invalid PDF"

**Error:** `pdfplumber.PDFSyntaxError` or `PyPDF2.PdfReadError`

**Cause:** PDF file is damaged or incomplete

**Solutions:**

1. **Try alternative library:**
   ```bash
   # Try PyPDF2 if pdfplumber fails
   python scripts/extract_forms.py document.pdf
   ```

2. **Repair PDF with external tool:**

   **Online:** Use https://www.ilovepdf.com/repair-pdf

   **Command-line:**
   ```bash
   # Using qpdf
   qpdf --repair-input document.pdf repaired.pdf
   ```

3. **Verify file integrity:**
   ```bash
   # Check file size (should be > 0)
   ls -lh document.pdf

   # Check file type
   file document.pdf
   ```

### Empty extraction results

**Cause:** No content extracted despite successful execution

**Solutions:**

1. **Check page count:**
   ```python
   import pdfplumber
   with pdfplumber.open("document.pdf") as pdf:
       print(f"Total pages: {len(pdf.pages)}")
   ```

2. **Verify page content:**
   ```bash
   # Extract from first page only
   python scripts/extract_text.py document.pdf --page-range "1"
   ```

3. **Check if image-based PDF:**
   ```python
   import pdfplumber
   with pdfplumber.open("document.pdf") as pdf:
       page = pdf.pages[0]
       images = page.images
       print(f"Images on page: {len(images)}")
   ```

4. **Try OCR:**
   ```bash
   python scripts/extract_text.py document.pdf --ocr --language eng
   ```

## Layout-Specific Problems

### Multi-column text mixed incorrectly

**Symptom:** Text from different columns interleaved

**Cause:** pdfplumber doesn't recognize column boundaries

**Solution:**

```bash
# Extract with layout preservation
python scripts/extract_text.py document.pdf --preserve-layout
```

**Manual column separation:**

```python
import pdfplumber

with pdfplumber.open("document.pdf") as pdf:
    page = pdf.pages[0]

    # Define column boundaries
    left_column = page.crop((0, 0, page.width/2, page.height))
    right_column = page.crop((page.width/2, 0, page.width, page.height))

    left_text = left_column.extract_text()
    right_text = right_column.extract_text()
```

### Header/footer included in extraction

**Symptom:** Page numbers, footnotes extracted with content

**Solution:**

```python
import pdfplumber

with pdfplumber.open("document.pdf") as pdf:
    page = pdf.pages[0]

    # Crop to exclude header (top 100 points) and footer (bottom 50 points)
    cropped = page.crop((0, 100, page.width, page.height - 50))
    text = cropped.extract_text()
```

### Table merged with surrounding text

**Symptom:** Table rows include non-table content

**Cause:** Extraction strategy not matching table boundaries

**Solutions:**

1. **Use different strategy:**
   ```python
   tables = page.extract_tables({
       'vertical_strategy': 'lines',  # Use lines instead of text
       'horizontal_strategy': 'lines',
   })
   ```

2. **Define explicit coordinates:**
   ```python
   # Crop to table area first
   cropped = page.crop((x1, y1, x2, y2))
   tables = cropped.extract_tables()
   ```

### Merged cells extracted incorrectly

**Symptom:** Merged cells appear as None or empty strings

**Solution:**

```bash
python scripts/extract_tables.py document.pdf --merge-merged-cells
```

**Manual cell merging:**

```python
def merge_cells(table):
    """Fill None cells with empty strings"""
    merged = []
    for row in table:
        merged_row = [cell if cell is not None else '' for cell in row]
        merged.append(merged_row)
    return merged
```

## OCR Quality Issues

### Poor OCR accuracy

**Symptoms:** Misrecognized characters, garbled text

**Solutions:**

1. **Pre-process images:**
   ```python
   from PIL import Image, ImageEnhance, ImageFilter

   def preprocess_image(image):
       # Convert to grayscale
       image = image.convert('L')

       # Increase contrast
       enhancer = ImageEnhance.Contrast(image)
       image = enhancer.enhance(2.0)

       # Apply sharpening
       image = image.filter(ImageFilter.SHARPEN)

       # Apply thresholding
       image = image.point(lambda x: 0 if x < 128 else 255, '1')

       return image
   ```

2. **Use correct language:**
   ```bash
   python scripts/extract_text.py document.pdf \
     --ocr --language eng+chi_sim
   ```

3. **Adjust Tesseract parameters:**
   ```python
   import pytesseract
   config = '--psm 6'  # Assume a single uniform block of text
   text = pytesseract.image_to_string(image, config=config)
   ```

4. **Increase DPI for PDF to image conversion:**
   ```python
   from pdf2image import convert_from_path
   images = convert_from_path("document.pdf", dpi=300)  # Higher DPI
   ```

### OCR fails completely

**Error:** Empty results from OCR extraction

**Solutions:**

1. **Verify language data installed:**
   ```bash
   tesseract --list-langs
   ```

2. **Install missing language data:**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install tesseract-ocr-eng tesseract-ocr-chi-sim

   # macOS
   brew install tesseract-lang
   ```

3. **Test OCR on single page:**
   ```bash
   python scripts/extract_text.py document.pdf \
     --page-range "1" --ocr
   ```

## Performance Optimization

### Slow extraction on large PDFs

**Cause:** Processing all pages at once

**Solutions:**

1. **Process specific pages:**
   ```bash
   python scripts/extract_tables.py large.pdf --page-range "1-10"
   ```

2. **Process in batches:**
   ```python
   import pdfplumber

   with pdfplumber.open("large.pdf") as pdf:
       # Process pages 1-10, then 11-20, etc.
       for start in range(0, len(pdf.pages), 10):
           end = min(start + 10, len(pdf.pages))
           for page in pdf.pages[start:end]:
               text = page.extract_text()
               # Process text...
   ```

3. **Disable unnecessary features:**
   ```bash
   # Don't use tabula unless needed (slower)
   python scripts/extract_tables.py document.pdf \
     # (omit --use-tabula)
   ```

### High memory usage

**Cause:** Loading entire PDF into memory

**Solution:**

```python
import pdfplumber

# Process pages one at a time
with pdfplumber.open("large.pdf") as pdf:
    for i, page in enumerate(pdf.pages):
        text = page.extract_text()
        # Process text immediately
        process_text(text)

        # Clear memory
        del page
```

### Extraction takes too long with tabula-py

**Cause:** tabula-py is slower than pdfplumber

**Solution:**

1. **Use pdfplumber instead:**
   ```bash
   python scripts/extract_tables.py document.pdf
   # (omit --use-tabula)
   ```

2. **Limit to specific pages:**
   ```bash
   python scripts/extract_tables.py document.pdf \
     --use-tabula --page-range "1-5"
   ```

3. **Use Java's performance flags:**
   ```bash
   export JAVA_OPTS="-Xmx4g"
   python scripts/extract_tables.py document.pdf --use-tabula
   ```

## Memory Issues

### "MemoryError: Unable to allocate array"

**Cause:** Processing too many pages or large images

**Solutions:**

1. **Reduce DPI for OCR:**
   ```python
   from pdf2image import convert_from_path
   images = convert_from_path("document.pdf", dpi=200)  # Lower DPI
   ```

2. **Process in smaller chunks:**
   ```bash
   for i in range(1, total_pages, 5):
       python scripts/extract_text.py document.pdf --page-range "$i-$((i+4))"
   ```

3. **Increase swap space (Linux):**
   ```bash
   sudo fallocate -l 4G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   ```

## Format-Specific Issues

### PDF with images instead of text

**Symptom:** Text extraction returns empty, but PDF has visible text

**Cause:** PDF is image-based (scanned)

**Solution:**

```bash
python scripts/extract_text.py document.pdf --ocr --language eng
```

### Fillable forms return no fields

**Symptom:** `extract_forms.py` returns empty list

**Cause:**

1. PDF is not actually fillable (just looks like a form)
2. Form fields are flattened

**Solutions:**

1. **Check if form is fillable:**
   ```python
   from PyPDF2 import PdfReader
   with open("document.pdf", 'rb') as f:
       reader = PdfReader(f)
       print(f"Has fields: {reader.get_fields() is not None}")
   ```

2. **Use text extraction for non-fillable forms:**
   ```bash
   python scripts/extract_text.py form.pdf --preserve-layout
   ```

3. **Extract form layout:**
   ```python
   import pdfplumber
   with pdfplumber.open("form.pdf") as pdf:
       page = pdf.pages[0]
       words = page.extract_words()
       # Identify form field positions
   ```

### PDF with rotated pages

**Symptom:** Text extraction rotated or garbled

**Cause:** PDF pages are rotated

**Solution:**

```python
import pdfplumber

with pdfplumber.open("rotated.pdf") as pdf:
    for page in pdf.pages:
        # Check rotation
        if hasattr(page, 'rotation') and page.rotation:
            print(f"Page {page.page_number} rotated by {page.rotation} degrees")

        # Auto-rotate
        if hasattr(page, 'rotation') and page.rotation:
            page = page.rotate(-page.rotation)

        text = page.extract_text()
```

### PDF with embedded fonts not available

**Symptom:** Font warnings or missing characters

**Cause:** PDF uses custom fonts not installed on system

**Solutions:**

1. **Ignore font warnings (usually safe):**
   ```python
   import warnings
   warnings.filterwarnings('ignore', category=UserWarning)
   ```

2. **Use fallback extraction:**
   ```python
   # Extract text without font information
   text = page.extract_text()
   # Instead of page.extract_text(extra_attrs=['fontname'])
   ```

3. **Install required fonts (if available):**
   - Identify font name from warnings
   - Download and install font
   - Restart Python process

## Debugging Tips

### Enable verbose logging

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

import pdfplumber
# Now pdfplumber will log detailed information
```

### Extract PDF structure

```python
import pdfplumber

with pdfplumber.open("document.pdf") as pdf:
    for i, page in enumerate(pdf.pages):
        print(f"Page {i+1}:")
        print(f"  Width: {page.width}, Height: {page.height}")
        print(f"  Text: {len(page.extract_text() or '')} chars")
        print(f"  Images: {len(page.images)}")
        print(f"  Tables: {len(page.extract_tables())}")
```

### Visualize extraction

```python
import pdfplumber
from PIL import Image

with pdfplumber.open("document.pdf") as pdf:
    page = pdf.pages[0]

    # Save page as image
    img = page.to_image()
    img.save("page_preview.png")

    # Draw table boundaries
    tables = page.find_tables()
    img.debug_tables(tables)
    img.save("page_with_tables.png")
```

### Test on minimal example

```bash
# Create test PDF with one page
pdftk large.pdf cat 1 output test.pdf

# Extract from test PDF
python scripts/extract_tables.py test.pdf

# If test works, process in batches
```

## Getting Help

If issues persist:

1. Check [pdf_libraries_guide.md](pdf_libraries_guide.md) for library-specific issues
2. Check [extraction_patterns.md](extraction_patterns.md) for document-type specific issues
3. Verify all dependencies are installed and up to date:

```bash
pip install --upgrade pdfplumber PyPDF2 tabula-py pytesseract pillow
```

4. Provide debug information when reporting issues:

```python
import pdfplumber
import sys

print(f"Python version: {sys.version}")
print(f"pdfplumber version: {pdfplumber.__version__}")

try:
    import PyPDF2
    print(f"PyPDF2 version: {PyPDF2.__version__}")
except:
    print("PyPDF2 not available")
```


