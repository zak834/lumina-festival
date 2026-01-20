#!/usr/bin/env python3
"""
Apply article template configuration to generate article structure.
"""

import json
from typing import Dict, List, Any, Optional
from pathlib import Path


class ArticleTemplate:
    """Article template for generating structured content."""

    def __init__(self, template_config: Optional[Dict[str, Any]] = None):
        """
        Initialize template with configuration.

        Args:
            template_config: Dictionary containing template settings
                - sections: List of section configurations
                - title_format: Title formatting rules
                - paragraph_format: Default paragraph settings
        """
        self.config = template_config or self._default_config()

    def _default_config(self) -> Dict[str, Any]:
        """Return default template configuration."""
        return {
            "sections": [
                {
                    "type": "title",
                    "heading_level": 1,
                    "required": True
                },
                {
                    "type": "introduction",
                    "heading_level": 2,
                    "heading_text": "引言",
                    "min_paragraphs": 1,
                    "max_paragraphs": 3
                },
                {
                    "type": "content",
                    "heading_level": 2,
                    "heading_text": "正文",
                    "min_paragraphs": 3,
                    "max_paragraphs": 10,
                    "allow_subsections": True
                },
                {
                    "type": "conclusion",
                    "heading_level": 2,
                    "heading_text": "结语",
                    "min_paragraphs": 1,
                    "max_paragraphs": 2
                }
            ],
            "title_format": {
                "style": "center",
                "font_size": 18,
                "bold": True
            },
            "paragraph_format": {
                "font_size": 12,
                "line_spacing": 1.5,
                "indent_first_line": True
            }
        }

    def load_config(self, config_path: str) -> bool:
        """
        Load template configuration from JSON file.

        Args:
            config_path: Path to JSON configuration file

        Returns:
            True if loaded successfully, False otherwise
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            return True
        except Exception as e:
            print(f"ERROR: Failed to load config: {e}")
            return False

    def save_config(self, config_path: str) -> bool:
        """
        Save current template configuration to JSON file.

        Args:
            config_path: Path to save configuration

        Returns:
            True if saved successfully, False otherwise
        """
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"ERROR: Failed to save config: {e}")
            return False

    def generate_structure(self, content: Dict[str, str]) -> str:
        """
        Generate article structure based on template and provided content.

        Args:
            content: Dictionary mapping section types to their content

        Returns:
            Markdown formatted article structure
        """
        markdown_parts = []

        for section in self.config.get("sections", []):
            section_type = section["type"]

            if section_type == "title":
                title = content.get("title", "文章标题")
                markdown_parts.append(f"# {title}\n")
                continue

            # Get section heading
            heading_level = section.get("heading_level", 2)
            heading_text = section.get("heading_text", self._default_heading_text(section_type))

            if heading_text:
                heading_prefix = "#" * heading_level
                markdown_parts.append(f"\n{heading_prefix} {heading_text}\n")

            # Add section content
            section_content = content.get(section_type, "")

            if section_content:
                if isinstance(section_content, list):
                    # Handle list of paragraphs
                    for paragraph in section_content:
                        markdown_parts.append(f"\n{paragraph}")
                elif isinstance(section_content, dict):
                    # Handle subsections
                    if section.get("allow_subsections", False):
                        for subsection, sub_content in section_content.items():
                            markdown_parts.append(f"\n### {subsection}\n")
                            if isinstance(sub_content, list):
                                for para in sub_content:
                                    markdown_parts.append(f"\n{para}")
                            else:
                                markdown_parts.append(f"\n{sub_content}")
                else:
                    # Single paragraph content
                    markdown_parts.append(f"\n{section_content}")
            else:
                # Add placeholder if no content provided
                min_para = section.get("min_paragraphs", 1)
                for _ in range(min_para):
                    markdown_parts.append(f"\n[{section_type.upper()} 占位段落]")

        return '\n'.join(markdown_parts)

    def _default_heading_text(self, section_type: str) -> str:
        """Return default heading text for section type."""
        defaults = {
            "introduction": "引言",
            "content": "正文",
            "conclusion": "结语",
            "summary": "总结",
            "reference": "参考资料"
        }
        return defaults.get(section_type, section_type.capitalize())

    def get_template_preview(self) -> str:
        """
        Return a preview of the template structure.

        Returns:
            String representation of template structure
        """
        preview_lines = ["文章模板结构:\n"]

        for i, section in enumerate(self.config.get("sections", []), 1):
            section_type = section["type"]

            if section_type == "title":
                preview_lines.append(f"{i}. 标题 (H1)")
            else:
                heading_level = section.get("heading_level", 2)
                heading_text = section.get("heading_text", self._default_heading_text(section_type))
                min_para = section.get("min_paragraphs", 1)
                max_para = section.get("max_paragraphs", min_para)

                preview_lines.append(
                    f"{i}. {heading_text} (H{heading_level}): "
                    f"{min_para}-{max_para} 段落"
                )

        return '\n'.join(preview_lines)


def create_default_templates() -> Dict[str, Dict[str, Any]]:
    """
    Create default template configurations for common article types.

    Returns:
        Dictionary mapping article types to their configurations
    """
    templates = {
        "popular_science": {
            "sections": [
                {
                    "type": "title",
                    "heading_level": 1,
                    "required": True
                },
                {
                    "type": "hook",
                    "heading_level": 2,
                    "heading_text": "引人入胜的开场",
                    "min_paragraphs": 1,
                    "max_paragraphs": 1
                },
                {
                    "type": "background",
                    "heading_level": 2,
                    "heading_text": "背景介绍",
                    "min_paragraphs": 2,
                    "max_paragraphs": 3
                },
                {
                    "type": "main_content",
                    "heading_level": 2,
                    "heading_text": "核心内容",
                    "min_paragraphs": 4,
                    "max_paragraphs": 8,
                    "allow_subsections": True
                },
                {
                    "type": "application",
                    "heading_level": 2,
                    "heading_text": "实际应用",
                    "min_paragraphs": 2,
                    "max_paragraphs": 4
                },
                {
                    "type": "conclusion",
                    "heading_level": 2,
                    "heading_text": "总结",
                    "min_paragraphs": 1,
                    "max_paragraphs": 2
                }
            ]
        },

        "emotional_story": {
            "sections": [
                {
                    "type": "title",
                    "heading_level": 1,
                    "required": True
                },
                {
                    "type": "opening",
                    "heading_level": 2,
                    "heading_text": "故事开始",
                    "min_paragraphs": 1,
                    "max_paragraphs": 2
                },
                {
                    "type": "development",
                    "heading_level": 2,
                    "heading_text": "故事发展",
                    "min_paragraphs": 3,
                    "max_paragraphs": 6
                },
                {
                    "type": "climax",
                    "heading_level": 2,
                    "heading_text": "高潮",
                    "min_paragraphs": 1,
                    "max_paragraphs": 2
                },
                {
                    "type": "reflection",
                    "heading_level": 2,
                    "heading_text": "感悟",
                    "min_paragraphs": 2,
                    "max_paragraphs": 3
                }
            ]
        },

        "marketing_copy": {
            "sections": [
                {
                    "type": "title",
                    "heading_level": 1,
                    "required": True
                },
                {
                    "type": "pain_point",
                    "heading_level": 2,
                    "heading_text": "痛点",
                    "min_paragraphs": 1,
                    "max_paragraphs": 2
                },
                {
                    "type": "solution",
                    "heading_level": 2,
                    "heading_text": "解决方案",
                    "min_paragraphs": 2,
                    "max_paragraphs": 4
                },
                {
                    "type": "benefits",
                    "heading_level": 2,
                    "heading_text": "核心优势",
                    "min_paragraphs": 2,
                    "max_paragraphs": 3
                },
                {
                    "type": "social_proof",
                    "heading_level": 2,
                    "heading_text": "客户见证",
                    "min_paragraphs": 1,
                    "max_paragraphs": 2
                },
                {
                    "type": "cta",
                    "heading_level": 2,
                    "heading_text": "行动号召",
                    "min_paragraphs": 1,
                    "max_paragraphs": 1
                }
            ]
        },

        "news_report": {
            "sections": [
                {
                    "type": "title",
                    "heading_level": 1,
                    "required": True
                },
                {
                    "type": "lead",
                    "heading_level": 2,
                    "heading_text": "导语",
                    "min_paragraphs": 1,
                    "max_paragraphs": 2
                },
                {
                    "type": "details",
                    "heading_level": 2,
                    "heading_text": "详细内容",
                    "min_paragraphs": 3,
                    "max_paragraphs": 6
                },
                {
                    "type": "quotes",
                    "heading_level": 2,
                    "heading_text": "相关引述",
                    "min_paragraphs": 1,
                    "max_paragraphs": 3
                },
                {
                    "type": "context",
                    "heading_level": 2,
                    "heading_text": "背景信息",
                    "min_paragraphs": 1,
                    "max_paragraphs": 2
                }
            ]
        }
    }

    return templates


def apply_template(
    content: Dict[str, str],
    template_type: str = "default",
    custom_config: Optional[Dict[str, Any]] = None
) -> str:
    """
    Apply article template to generate structured content.

    Args:
        content: Dictionary mapping section types to their content
        template_type: Predefined template type or "default"
        custom_config: Custom template configuration

    Returns:
        Markdown formatted article structure

    Example:
        >>> content = {
        ...     "title": "人工智能的未来",
        ...     "introduction": "本文将探讨AI的发展趋势..."
        ... }
        >>> article = apply_template(content, "popular_science")
    """
    # Determine configuration
    if custom_config:
        config = custom_config
    elif template_type != "default":
        templates = create_default_templates()
        config = templates.get(template_type, {})
    else:
        config = None

    # Create template and generate structure
    template = ArticleTemplate(config)
    return template.generate_structure(content)


def list_available_templates() -> List[str]:
    """
    Return list of available template types.

    Returns:
        List of template type names
    """
    return list(create_default_templates().keys())


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage:")
        print("  python apply_template.py list                          # List templates")
        print("  python apply_template.py apply <template_type>          # Show template structure")
        print("  python apply_template.py export <template_type> <file>   # Export template config")
        print("\nAvailable template types:", ", ".join(list_available_templates()))
        sys.exit(1)

    command = sys.argv[1]

    if command == "list":
        print("Available templates:")
        for template_type in list_available_templates():
            print(f"  - {template_type}")

    elif command == "apply":
        if len(sys.argv) < 3:
            print("ERROR: Template type required")
            sys.exit(1)

        template_type = sys.argv[2]
        templates = create_default_templates()

        if template_type not in templates:
            print(f"ERROR: Unknown template type: {template_type}")
            sys.exit(1)

        template = ArticleTemplate(templates[template_type])
        print(template.get_template_preview())

    elif command == "export":
        if len(sys.argv) < 4:
            print("ERROR: Template type and output file required")
            sys.exit(1)

        template_type = sys.argv[2]
        output_file = sys.argv[3]
        templates = create_default_templates()

        if template_type not in templates:
            print(f"ERROR: Unknown template type: {template_type}")
            sys.exit(1)

        template = ArticleTemplate(templates[template_type])
        template.save_config(output_file)
        print(f"Template exported to: {output_file}")

    else:
        print(f"ERROR: Unknown command: {command}")
        sys.exit(1)
