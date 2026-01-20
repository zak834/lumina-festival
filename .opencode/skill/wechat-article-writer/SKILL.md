---
name: wechat-article-writer
description: Comprehensive WeChat Official Account article creation with template-based structure, dynamic style adjustment, and Word export with image support. Use when Claude needs to create, structure, format, or export articles for WeChat Official Accounts. Supports writing articles in various styles such as humorous, professional, and emotional tones. Applies configurable article templates and exports to Word format with embedded images. Adjusts writing style based on user preferences and manages article structure and formatting.
---

# WeChat Article Writer

## Overview

Create structured, well-formatted articles for WeChat Official Accounts with flexible templates, dynamic style adjustment, and Word export capabilities.

## Quick Start

### Basic Workflow

1. **Determine article requirements**: Ask user for article topic, type, and preferred style
2. **Select or create template**: Choose from presets or create custom template configuration
3. **Write article content**: Generate content based on template structure and style
4. **Export to Word**: Use `export_to_docx.py` to export with image support

### Prerequisites

Install python-docx package for Word export:
```bash
pip install python-docx
```

## Writing Articles

### Step 1: Gather Requirements

ALWAYS ask the user for these details before writing:

1. **Article topic/subject**: What is the article about?
2. **Article type**:科普、情感故事、营销文案、新闻报道、教程等
3. **Writing style**: What tone/approach? See [article-styles.md](references/article-styles.md) for options
4. **Target audience**: Who will read this?
5. **Length preference**: Short/medium/long or specific word count
6. **Special requirements**: Include images? Call to action? References?

If user is unsure, suggest options and explain trade-offs.

### Step 2: Select Template

Choose appropriate template based on article type:

**Preset templates (built-in):**
- `popular_science` - 科普文章
- `emotional_story` - 情感故事
- `marketing_copy` - 营销文案
- `news_report` - 新闻报道

**Check available templates:**
```bash
python scripts/apply_template.py list
```

**View template structure:**
```bash
python scripts/apply_template.py apply popular_science
```

For custom templates, see [template-examples.md](references/template-examples.md).

### Step 3: Write Content

Apply selected writing style from [article-styles.md](references/article-styles.md):

**Key style characteristics:**
- **正式专业**: Use formal language, avoid slang, data-driven
- **轻松幽默**: Casual tone, witty expressions, engaging
- **感性温暖**: Emotional language, personal anecdotes, relatable
- **干练简洁**: Short sentences, high information density, bullet points
- **激励鼓舞**: Positive language, motivational, empowering

**Writing guidelines:**
- Follow template structure strictly
- Match paragraph counts to template requirements
- Maintain consistent style throughout
- Include relevant examples and data
- Add engaging hooks and transitions

### Step 4: Export to Word

Use `export_to_docx.py` to export article:

```bash
# Basic export
python scripts/export_to_docx.py article.md output.docx

# Export with template configuration
python scripts/export_to_docx.py article.md output.docx template.json
```

**Markdown features supported:**
- Headings (# ## ### etc.)
- Bold (**text**), Italic (_text_)
- Lists (- item, 1. item)
- Images (![alt](path))
- Code blocks (```)
- Blockquotes (> quote)

## Template Configuration

### Using Preset Templates

Generate article structure with preset template:

```python
from scripts.apply_template import apply_template

content = {
    "title": "人工智能的未来",
    "hook": "你有没有想过...",
    "background": ["段落1", "段落2"],
    "main_content": {
        "技术趋势": ["要点1", "要点2"],
        "应用场景": ["场景1", "场景2"]
    },
    "application": ["应用段落1"],
    "conclusion": "总结段落"
}

article = apply_template(content, template_type="popular_science")
print(article)
```

### Creating Custom Templates

Create JSON configuration file:

```json
{
  "sections": [
    {
      "type": "title",
      "heading_level": 1,
      "required": true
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
      "max_paragraphs": 5
    }
  ]
}
```

See [template-examples.md](references/template-examples.md) for complete examples.

### Exporting Templates

Export preset template to JSON:

```bash
python scripts/apply_template.py export popular_science my_template.json
```

Then modify JSON to create custom version.

## Word Export with Images

### Including Images in Markdown

Add images to Markdown using standard syntax:

```markdown
![图片描述](path/to/image.jpg)

文章内容...

![图表](path/to/chart.png)
```

### Image Support

The export script:
- Embeds images directly in Word document
- Scales images to fit page width (5.5 inches)
- Adds captions if alt text provided
- Handles multiple images throughout document

**Supported image formats:**
- JPEG, JPG, PNG
- GIF (static)
- BMP

**Example:**
```markdown
# 我的文章标题

![示例图片](./assets/example.jpg "这是图片说明")

正文内容开始...

![数据图表](./charts/data.png "2024年数据图表")
```

### Exporting with Template Configuration

Create Word template configuration:

```json
{
  "font_name": "Microsoft YaHei",
  "font_size": 12,
  "line_spacing": 1.5
}
```

Export with template:

```bash
python scripts/export_to_docx.py article.md output.docx word_template.json
```

## Writing Style Guide

Refer to [article-styles.md](references/article-styles.md) for detailed style guidance.

### Style Selection Process

1. **Ask user**: "你希望这篇文章采用什么样的写作风格？" (What writing style do you prefer?)

2. **Present options**: Briefly describe relevant styles based on article type

3. **Confirm style**: Re-iterate chosen style and key characteristics

4. **Apply consistently**: Ensure entire article follows selected style

### Common Style Combinations

**Article type → Recommended style:**
- 科普文章 → 正式专业 or 轻松幽默
- 情感故事 → 感性温暖 + 故事叙述
- 产品推广 → 亲切友好 + 激励鼓舞
- 行业分析 → 深度分析 + 正式专业
- 教程指南 → 教程指南 + 亲切友好

### Style Adjustment During Writing

If user requests style change mid-article:
1. Note the change point
2. Continue with new style
3. Optionally revise previous sections if requested
4. Maintain consistency within each section

## Complete Example Workflow

### User Request: "帮我写一篇关于人工智能的科普文章"

**Step 1: Gather requirements**
- 问用户："这篇文章主要想介绍AI的哪个方面？比如基础概念、应用场景、发展趋势？"
- "目标读者是普通大众还是有一定技术背景的人？"
- "希望用什么风格？正式专业还是轻松幽默？"

**User answers:**
- 介绍AI的基础应用和发展趋势
- 普通大众
- 轻松幽默的风格

**Step 2: Select template**
Use `popular_science` template for this type.

**Step 3: Write content**
Apply humorous style characteristics:
- 使用口语化表达
- 适当使用网络流行语
- 加入轻松的调侃和比喻
- 避免过于技术化的术语

**Step 4: Structure and export**
Apply template structure, export to Word with images if needed.

## Resources

### scripts/

**export_to_docx.py**
Convert Markdown to Word document with image support.
- Command-line: `python export_to_docx.py <markdown_file> <output_docx> [template_config]`
- Python API: `export_to_word(markdown_content, output_path, images, template_config)`

**apply_template.py**
Generate article structure from templates.
- Command-line: `python apply_template.py list/apply/export`
- Python API: `apply_template(content, template_type, custom_config)`

### references/

**article-styles.md**
Comprehensive writing style guide with 10+ style types:
- 正式专业
- 轻松幽默
- 感性温暖
- 干练简洁
- 亲切友好
- 激励鼓舞
- 故事叙述
- 深度分析
- 教程指南
- 时事热点

Use this reference whenever adjusting writing style.

**template-examples.md**
Template configuration examples and documentation:
- 4 preset templates (popular_science, emotional_story, marketing_copy, news_report)
- Custom template examples
- Template design principles
- Best practices

Consult this when creating or modifying templates.

### assets/

Store article assets here:
- Images for embedding in Word exports
- Custom template JSON files
- Example documents
