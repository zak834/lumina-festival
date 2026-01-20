# PDF Data Extraction Patterns

Common patterns and strategies for extracting structured data from various PDF document types.

## Table of Contents

- [Invoice Extraction](#invoice-extraction)
- [Receipt Processing](#receipt-processing)
- [Financial Reports](#financial-reports)
- [Survey/Questionnaire](#surveyquestionnaire)
- [Government Forms](#government-forms)
- [Scientific Papers](#scientific-papers)
- [Product Catalogs](#product-catalogs)
- [Bank Statements](#bank-statements)

## Invoice Extraction

### Document Characteristics

- Header with company information
- Line items in table format
- Subtotals, taxes, totals
- Date and invoice number

### Extraction Strategy

```bash
python scripts/structured_data_extractor.py invoice.pdf \
  --extract-tables --extract-text \
  --output invoice_data.json
```

### Expected Output Structure

```json
{
  "metadata": {
    "title": "INVOICE #12345",
    "date": "2024-01-15"
  },
  "tables": [
    {
      "page": 1,
      "rows": [
        ["Description", "Quantity", "Unit Price", "Total"],
        ["Product A", "10", "$100.00", "$1,000.00"]
      ]
    }
  ],
  "forms": []
}
```

### Key Fields to Extract

- Invoice number (usually in header)
- Date (invoice date, due date)
- Vendor information (name, address)
- Line items (description, quantity, price, total)
- Subtotal, tax, grand total
- Payment terms
- Contact information

### Common Challenges

- **Multiple tables**: Filter by page and context
- **Currency symbols**: Strip and convert to numbers
- **Merged cells**: Use `--merge-merged-cells` flag
- **Text-based tables**: Use `preserve-layout` option

### Post-Processing

```python
# Extract invoice number from text
import re
invoice_num = re.search(r'Invoice\s*#?\s*(\d+)', text).group(1)

# Parse currency values
import locale
locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
total = locale.atof('$1,000.00'.replace('$', ''))
```

## Receipt Processing

### Document Characteristics

- Date and time stamp
- Store name and location
- Itemized list of purchases
- Payment method and amount

### Extraction Strategy

```bash
python scripts/extract_text.py receipt.pdf \
  --preserve-layout \
  --output receipt_text.json
```

### Key Fields to Extract

- Transaction date and time
- Store name/address
- Individual items (name, price, quantity)
- Subtotal, tax, total
- Payment method
- Transaction ID

### Common Challenges

- **No tables**: Text is usually unstructured
- **Variable layouts**: Different stores have different formats
- **Multi-page receipts**: Handle page breaks correctly

### Post-Processing Pattern

```python
# Parse items from unstructured text
import re

def parse_receipt_items(text):
    items = []
    # Match pattern: ITEM_NAME $PRICE
    pattern = r'(.+?)\s+\$(\d+\.\d{2})'
    matches = re.findall(pattern, text)

    for name, price in matches:
        items.append({
            'name': name.strip(),
            'price': float(price)
        })

    return items
```

## Financial Reports

### Document Characteristics

- Multiple tables across many pages
- Header/footer information
- Charts and graphs (images)
- Summary statistics

### Extraction Strategy

```bash
python scripts/extract_tables.py financial_report.pdf \
  --page-range "1-10" \
  --use-tabula \
  --output financial_data.xlsx
```

### Key Fields to Extract

- Balance sheet tables
- Income statement tables
- Cash flow tables
- Financial ratios
- Year-over-year comparisons

### Common Challenges

- **Continued tables**: Tables spanning multiple pages
- **Footer noise**: Page numbers and footnotes in tables
- **Merged cells**: Use advanced merging strategies

### Advanced Pattern

```python
# Merge continued tables
def merge_continued_tables(tables):
    merged = []
    current_table = None

    for table in tables:
        if is_continuation(table, current_table):
            # Skip header row
            current_table['rows'].extend(table['rows'][1:])
        else:
            if current_table:
                merged.append(current_table)
            current_table = table

    if current_table:
        merged.append(current_table)

    return merged
```

## Survey/Questionnaire

### Document Characteristics

- Questions in various formats (multiple choice, text, rating)
- Checkbox or radio button options
- Response fields
- Scoring information

### Extraction Strategy

```bash
python scripts/extract_forms.py survey.pdf \
  --include-empty \
  --output survey_responses.json
```

### Key Fields to Extract

- Question text
- Question type (multiple choice, text, rating)
- Available options
- User responses
- Scoring/rubric information

### Common Challenges

- **Non-fillable forms**: Forms are not interactive
- **Mixed formats**: Text and form fields combined
- **Scoring information**: Embedded in text

### Alternative Strategy (Non-fillable Forms)

```bash
# Use text extraction for non-fillable forms
python scripts/extract_text.py survey.pdf \
  --preserve-layout \
  --output survey_structure.json
```

## Government Forms

### Document Characteristics

- Structured sections with headers
- Checkboxes and radio buttons
- Signature fields
- Instructions mixed with fields

### Extraction Strategy

```bash
python scripts/structured_data_extractor.py form.pdf \
  --extract-forms --extract-text \
  --output form_data.json
```

### Key Fields to Extract

- Form title and version
- Personal information fields
- Checkbox/radio button selections
- Signature fields (note: may not extract actual signatures)
- Form sections

### Common Challenges

- **Complex layouts**: Multiple columns, sections
- **Instructions**: Need to separate from actual data
- **Signatures**: May not extract signature images

### Pattern for Processing Checkboxes

```python
def process_checkboxes(fields):
    checkbox_fields = [f for f in fields if f['type'] in ['checkbox', 'radio']]

    selected = []
    for field in checkbox_fields:
        if field['value'] and field['value'].lower() in ['on', 'yes', 'selected']:
            selected.append(field['name'])

    return selected
```

## Scientific Papers

### Document Characteristics

- Abstract, introduction, methodology, results, conclusion
- Tables with data
- Figures and captions
- References

### Extraction Strategy

```bash
python scripts/structured_data_extractor.py paper.pdf \
  --extract-tables --extract-text \
  --preserve-layout \
  --output paper_data.json
```

### Key Fields to Extract

- Title and authors
- Abstract text
- Section headers
- Data tables
- Figure captions
- References

### Common Challenges

- **Multi-column layouts**: Text extraction may mix columns
- **Equations**: Special characters and formatting
- **Citations**: Complex reference formatting

### Pattern for Section Extraction

```python
def extract_sections(text):
    sections = {}
    current_section = None

    lines = text.split('\n')
    for line in lines:
        # Detect section headers (e.g., "1. Introduction")
        if re.match(r'^\d+\.\s+[A-Z]', line):
            current_section = line
            sections[current_section] = []
        elif current_section:
            sections[current_section].append(line)

    return sections
```

## Product Catalogs

### Document Characteristics

- Product listings with images
- Specifications in table or list format
- Pricing information
- Product codes

### Extraction Strategy

```bash
python scripts/extract_tables.py catalog.pdf \
  --use-tabula \
  --output catalog_products.json
```

### Key Fields to Extract

- Product name
- Product code/SKU
- Specifications (size, color, etc.)
- Price
- Description
- Availability

### Common Challenges

- **Images**: Need separate extraction
- **Multi-line descriptions**: Text may span multiple cells
- **Inconsistent formatting**: Different product types have different layouts

### Pattern for Product Normalization

```python
def normalize_product(row):
    return {
        'sku': extract_sku(row[0]),
        'name': row[1].strip(),
        'price': parse_price(row[2]),
        'stock': row[3].strip(),
        'specs': extract_specs(row[4])
    }
```

## Bank Statements

### Document Characteristics

- Account summary
- Transaction list (date, description, amount, balance)
- Period summary (opening/closing balance)
- Account information

### Extraction Strategy

```bash
python scripts/extract_tables.py statement.pdf \
  --page-range "all" \
  --output transactions.json
```

### Key Fields to Extract

- Account number
- Statement period
- Transaction date
- Transaction description
- Amount (debit/credit)
- Running balance
- Opening and closing balance

### Common Challenges

- **Header rows**: Multiple header rows across pages
- **Totals/summaries**: Need to filter out
- **Multi-line descriptions**: Transaction details span multiple lines

### Pattern for Transaction Processing

```python
def parse_transactions(table_rows):
    transactions = []

    for row in table_rows[1:]:  # Skip header
        if is_summary_row(row):
            continue  # Skip summary rows

        transactions.append({
            'date': parse_date(row[0]),
            'description': row[1],
            'amount': parse_amount(row[2]),
            'balance': parse_amount(row[3])
        })

    return transactions

def is_summary_row(row):
    summary_keywords = ['total', 'balance', 'opening', 'closing']
    return any(kw in str(row).lower() for kw in summary_keywords)
```

## General Best Practices

### 1. Validate Output

Always validate extracted data:

```python
def validate_invoice_data(data):
    assert 'tables' in data, "No tables found"
    assert data['tables'], "Tables list is empty"
    assert len(data['tables'][0]['rows']) > 0, "First table is empty"
```

### 2. Handle Missing Data

```python
def safe_get(dictionary, key, default=None):
    return dictionary.get(key, default)
```

### 3. Normalize Data Types

```python
def normalize_currency(value):
    if isinstance(value, (int, float)):
        return value
    # Remove currency symbols and commas
    cleaned = str(value).replace('$', '').replace(',', '')
    return float(cleaned)
```

### 4. Log Processing Steps

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info(f"Processing {len(tables)} tables")
logger.warning(f"Missing field: {field_name}")
logger.error(f"Extraction failed on page {page_num}")
```

### 5. Test on Sample Pages

Before processing entire document:

```bash
# Extract from first 2 pages only
python scripts/extract_tables.py document.pdf \
  --page-range "1-2" \
  --output sample.json
```

## Troubleshooting

See [troubleshooting.md](troubleshooting.md) for:
- Common extraction errors
- Layout-specific issues
- Performance optimization
- OCR quality improvement
