#!/usr/bin/env python3
"""
Export Markdown content to Word document with image support.
"""

import re
import os
import sys
from pathlib import Path
from typing import Optional, Dict, List, Any
import json


class MarkdownToDocxConverter:
    """Convert Markdown to Word document preserving formatting and images."""

    def __init__(self, template_config: Optional[Dict[str, Any]] = None):
        """
        Initialize converter with optional template configuration.

        Args:
            template_config: Dictionary containing template settings
                - title_font: Title font settings
                - heading_styles: Heading level styles
                - paragraph_styles: Default paragraph styles
        """
        self.template_config = template_config or {}
        self._check_dependencies()

    def _check_dependencies(self):
        """Check if required packages are installed."""
        try:
            from docx import Document
            from docx.shared import Pt, Inches, RGBColor
            from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
            self._docx_available = True
        except ImportError:
            print("ERROR: python-docx package is required.")
            print("Install with: pip install python-docx")
            self._docx_available = False

    def convert(
        self,
        markdown_content: str,
        output_path: str,
        images: Optional[Dict[str, str]] = None,
        styles: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Convert Markdown content to Word document.

        Args:
            markdown_content: Markdown text to convert
            output_path: Path to save the Word document
            images: Dictionary mapping image paths to captions/alt text
            styles: Style overrides for the document

        Returns:
            True if successful, False otherwise
        """
        if not self._docx_available:
            return False

        try:
            from docx import Document
            from docx.shared import Pt, Inches, RGBColor
            from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
            from docx.oxml.ns import qn

            # Create new document
            doc = Document()

            # Apply template styles if provided
            styles = {**self.template_config, **(styles or {})}
            self._apply_document_styles(doc, styles)

            # Process markdown content line by line
            lines = markdown_content.split('\n')
            i = 0

            while i < len(lines):
                line = lines[i].rstrip()

                # Skip empty lines
                if not line:
                    doc.add_paragraph()
                    i += 1
                    continue

                # Handle headings
                if line.startswith('#'):
                    level = len(line) - len(line.lstrip('#'))
                    if level <= 6:
                        heading_text = line.lstrip('#').strip()
                        doc.add_heading(heading_text, level=min(level, 9))
                        i += 1
                        continue

                # Handle images (Markdown format: ![alt](path))
                img_match = re.match(r'!\[(.*?)\]\((.*?)\)', line)
                if img_match:
                    alt_text = img_match.group(1)
                    img_path = img_match.group(2)
                    self._add_image(doc, img_path, alt_text)
                    i += 1
                    continue

                # Handle horizontal rules
                if re.match(r'^[-*_]{3,}$', line.strip()):
                    doc.add_paragraph('_' * 50)
                    i += 1
                    continue

                # Handle lists (unordered)
                if re.match(r'^[\s]*[-*+]\s+', line):
                    self._add_list_item(doc, line, ordered=False)
                    i += 1
                    continue

                # Handle lists (ordered)
                if re.match(r'^[\s]*\d+\.\s+', line):
                    self._add_list_item(doc, line, ordered=True)
                    i += 1
                    continue

                # Handle blockquotes
                if line.startswith('>'):
                    quote_text = line.lstrip('>').strip()
                    p = doc.add_paragraph(quote_text)
                    p.style = 'Quote'
                    p.left_indent = Inches(0.5)
                    i += 1
                    continue

                # Handle code blocks (simple version)
                if line.startswith('```'):
                    i += 1
                    code_lines = []
                    while i < len(lines) and not lines[i].startswith('```'):
                        code_lines.append(lines[i])
                        i += 1
                    self._add_code_block(doc, '\n'.join(code_lines))
                    i += 1
                    continue

                # Handle inline formatting and normal paragraphs
                self._add_formatted_paragraph(doc, line)

                i += 1

            # Add images from dictionary if any
            if images:
                for img_path, caption in images.items():
                    if os.path.exists(img_path):
                        self._add_image(doc, img_path, caption)

            # Save document
            doc.save(output_path)
            return True

        except Exception as e:
            print(f"ERROR: Failed to convert document: {e}")
            return False

    def _apply_document_styles(self, doc, styles: Dict[str, Any]):
        """Apply template styles to document."""
        from docx.shared import Pt, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        # Apply font settings if specified
        if 'font_name' in styles:
            style = doc.styles['Normal']
            font = style.font
            font.name = styles['font_name']
            font.size = Pt(styles.get('font_size', 11))

        if 'line_spacing' in styles:
            style = doc.styles['Normal']
            paragraph_format = style.paragraph_format
            paragraph_format.line_spacing = styles['line_spacing']

    def _add_image(self, doc, img_path: str, caption: str = ""):
        """Add image to document with optional caption."""
        from docx.shared import Inches

        if not os.path.exists(img_path):
            print(f"WARNING: Image not found: {img_path}")
            return

        try:
            # Add image, scale to fit width
            doc.add_picture(img_path, width=Inches(5.5))

            # Add caption if provided
            if caption:
                p = doc.add_paragraph()
                run = p.add_run(caption)
                run.italic = True
                p.alignment = 0  # Left align

        except Exception as e:
            print(f"WARNING: Failed to add image {img_path}: {e}")

    def _add_list_item(self, doc, line: str, ordered: bool = False):
        """Add list item to document."""
        from docx.shared import Pt

        # Remove list marker
        if ordered:
            text = re.sub(r'^[\s]*\d+\.\s+', '', line)
        else:
            text = re.sub(r'^[\s]*[-*+]\s+', '', line)

        p = doc.add_paragraph(text, style='List Number' if ordered else 'List Bullet')

    def _add_code_block(self, doc, code: str):
        """Add code block to document."""
        from docx.shared import Pt
        from docx.oxml.ns import qn

        # Create paragraph for code
        p = doc.add_paragraph()

        # Set monospace font
        run = p.add_run(code)
        run.font.name = 'Courier New'
        run.font.size = Pt(9)

        # Add light gray background (simplified)
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.right_indent = Inches(0.5)
        p.paragraph_format.space_after = Pt(6)

    def _add_formatted_paragraph(self, doc, line: str):
        """Add paragraph with inline formatting (bold, italic, code)."""
        from docx.shared import Pt
        from docx.oxml.ns import qn

        p = doc.add_paragraph()

        # Process inline formatting
        parts = re.split(r'(\*\*.*?\*\*|__.*?__|_.*?|\*.*?\*|`.*?`)', line)

        for part in parts:
            if not part:
                continue

            # Bold
            if (part.startswith('**') and part.endswith('**')) or \
               (part.startswith('__') and part.endswith('__')):
                text = part[2:-2]
                run = p.add_run(text)
                run.bold = True
            # Italic
            elif (part.startswith('_') and part.endswith('_')) or \
                 (part.startswith('*') and not part.endswith('*')):
                text = part[1:-1]
                run = p.add_run(text)
                run.italic = True
            # Inline code
            elif part.startswith('`') and part.endswith('`'):
                text = part[1:-1]
                run = p.add_run(text)
                run.font.name = 'Courier New'
                run.font.size = Pt(10)
                # Add background color simulation with border
                run.font.color.rgb = None  # Keep default
            # Normal text
            else:
                p.add_run(part)


def export_to_word(
    markdown_content: str,
    output_path: str,
    images: Optional[Dict[str, str]] = None,
    template_config: Optional[str] = None
) -> bool:
    """
    Export Markdown content to Word document.

    Args:
        markdown_content: Markdown text to convert
        output_path: Path where Word document will be saved
        images: Dictionary mapping image file paths to captions
        template_config: JSON string or file path containing template configuration

    Returns:
        True if export successful, False otherwise

    Example:
        >>> markdown = "# Hello World\n\nThis is a **test**."
        >>> export_to_word(markdown, "output.docx")
    """
    # Load template configuration if provided
    config = None
    if template_config:
        try:
            if os.path.exists(template_config):
                with open(template_config, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            else:
                config = json.loads(template_config)
        except Exception as e:
            print(f"WARNING: Failed to load template config: {e}")

    # Create converter and export
    converter = MarkdownToDocxConverter(config)
    return converter.convert(markdown_content, output_path, images)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python export_to_docx.py <markdown_file> <output_docx> [template_config]")
        print("\nExample:")
        print("  python export_to_docx.py article.md output.docx")
        print("  python export_to_docx.py article.md output.docx template.json")
        sys.exit(1)

    markdown_file = sys.argv[1]
    output_docx = sys.argv[2]
    template_config = sys.argv[3] if len(sys.argv) > 3 else None

    if not os.path.exists(markdown_file):
        print(f"ERROR: Markdown file not found: {markdown_file}")
        sys.exit(1)

    with open(markdown_file, 'r', encoding='utf-8') as f:
        markdown_content = f.read()

    success = export_to_word(markdown_content, output_docx, template_config=template_config)

    if success:
        print(f"SUCCESS: Word document exported to {output_docx}")
    else:
        print("ERROR: Failed to export Word document")
        sys.exit(1)
