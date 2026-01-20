# 模板配置示例

本文档提供了微信公众号文章模板的配置示例，包括不同文章类型的模板结构和自定义模板的创建方法。

## 模板配置结构

```json
{
  "sections": [
    {
      "type": "section_type",
      "heading_level": 1,
      "heading_text": "章节标题",
      "min_paragraphs": 1,
      "max_paragraphs": 3,
      "required": true,
      "allow_subsections": false
    }
  ],
  "title_format": {
    "style": "center",
    "font_size": 18,
    "bold": true
  },
  "paragraph_format": {
    "font_size": 12,
    "line_spacing": 1.5,
    "indent_first_line": true
  }
}
```

### 配置字段说明

#### sections (必需)
文章各部分的配置列表。

| 字段 | 类型 | 说明 | 示例值 |
|-----|------|------|--------|
| type | string | 章节类型标识 | "introduction", "content" |
| heading_level | integer | 标题级别 (1-6) | 1, 2, 3 |
| heading_text | string | 章节标题文字 | "引言", "正文" |
| min_paragraphs | integer | 最少段落数 | 1, 2 |
| max_paragraphs | integer | 最多段落数 | 3, 5 |
| required | boolean | 是否必需 | true, false |
| allow_subsections | boolean | 是否允许子章节 | true, false |

#### title_format (可选)
标题格式设置。

| 字段 | 类型 | 说明 | 示例值 |
|-----|------|------|--------|
| style | string | 对齐方式 | "center", "left" |
| font_size | integer | 字号 | 16, 18, 20 |
| bold | boolean | 是否加粗 | true, false |

#### paragraph_format (可选)
段落格式设置。

| 字段 | 类型 | 说明 | 示例值 |
|-----|------|------|--------|
| font_size | integer | 字号 | 12, 14 |
| line_spacing | number | 行间距 | 1.5, 2.0 |
| indent_first_line | boolean | 是否首行缩进 | true, false |

## 预设模板示例

### 科普文章模板 (popular_science.json)

```json
{
  "sections": [
    {
      "type": "title",
      "heading_level": 1,
      "required": true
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
      "allow_subsections": true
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
}
```

### 情感故事模板 (emotional_story.json)

```json
{
  "sections": [
    {
      "type": "title",
      "heading_level": 1,
      "required": true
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
}
```

### 营销文案模板 (marketing_copy.json)

```json
{
  "sections": [
    {
      "type": "title",
      "heading_level": 1,
      "required": true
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
}
```

### 新闻报道模板 (news_report.json)

```json
{
  "sections": [
    {
      "type": "title",
      "heading_level": 1,
      "required": true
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
```

## 自定义模板示例

### 简单文章模板 (simple_article.json)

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
      "heading_text": "简介",
      "min_paragraphs": 1,
      "max_paragraphs": 2
    },
    {
      "type": "content",
      "heading_level": 2,
      "heading_text": "正文",
      "min_paragraphs": 3,
      "max_paragraphs": 5
    },
    {
      "type": "conclusion",
      "heading_level": 2,
      "heading_text": "总结",
      "min_paragraphs": 1,
      "max_paragraphs": 1
    }
  ]
}
```

### 长篇深度文章模板 (deep_dive.json)

```json
{
  "sections": [
    {
      "type": "title",
      "heading_level": 1,
      "required": true
    },
    {
      "type": "abstract",
      "heading_level": 2,
      "heading_text": "摘要",
      "min_paragraphs": 1,
      "max_paragraphs": 1
    },
    {
      "type": "introduction",
      "heading_level": 2,
      "heading_text": "引言",
      "min_paragraphs": 2,
      "max_paragraphs": 3
    },
    {
      "type": "chapter1",
      "heading_level": 2,
      "heading_text": "第一部分",
      "min_paragraphs": 3,
      "max_paragraphs": 6,
      "allow_subsections": true
    },
    {
      "type": "chapter2",
      "heading_level": 2,
      "heading_text": "第二部分",
      "min_paragraphs": 3,
      "max_paragraphs": 6,
      "allow_subsections": true
    },
    {
      "type": "analysis",
      "heading_level": 2,
      "heading_text": "深度分析",
      "min_paragraphs": 4,
      "max_paragraphs": 8
    },
    {
      "type": "summary",
      "heading_level": 2,
      "heading_text": "总结",
      "min_paragraphs": 2,
      "max_paragraphs": 3
    },
    {
      "type": "references",
      "heading_level": 2,
      "heading_text": "参考资料",
      "min_paragraphs": 1,
      "max_paragraphs": 3
    }
  ]
}
```

### 教程指南模板 (tutorial.json)

```json
{
  "sections": [
    {
      "type": "title",
      "heading_level": 1,
      "required": true
    },
    {
      "type": "overview",
      "heading_level": 2,
      "heading_text": "概述",
      "min_paragraphs": 1,
      "max_paragraphs": 2
    },
    {
      "type": "prerequisites",
      "heading_level": 2,
      "heading_text": "前置条件",
      "min_paragraphs": 1,
      "max_paragraphs": 2
    },
    {
      "type": "steps",
      "heading_level": 2,
      "heading_text": "步骤",
      "min_paragraphs": 5,
      "max_paragraphs": 10
    },
    {
      "type": "examples",
      "heading_level": 2,
      "heading_text": "示例",
      "min_paragraphs": 2,
      "max_paragraphs": 4
    },
    {
      "type": "troubleshooting",
      "heading_level": 2,
      "heading_text": "常见问题",
      "min_paragraphs": 1,
      "max_paragraphs": 3
    },
    {
      "type": "conclusion",
      "heading_level": 2,
      "heading_text": "总结",
      "min_paragraphs": 1,
      "max_paragraphs": 1
    }
  ]
}
```

## 模板使用方法

### 方法1：使用预设模板

```bash
# 查看可用模板
python scripts/apply_template.py list

# 查看模板结构
python scripts/apply_template.py apply popular_science

# 导出模板配置
python scripts/apply_template.py export popular_science my_template.json
```

### 方法2：使用自定义模板

```python
from scripts.apply_template import apply_template

# 准备内容
content = {
    "title": "人工智能的未来",
    "introduction": "本文将探讨AI的发展趋势...",
    "content": [
        "第一个核心观点...",
        "第二个核心观点...",
        "第三个核心观点..."
    ],
    "conclusion": "人工智能前景广阔..."
}

# 应用模板生成文章结构
article_structure = apply_template(content, template_type="popular_science")
print(article_structure)
```

### 方法3：创建自定义模板

1. 创建 JSON 配置文件（如 `custom_template.json`）
2. 使用脚本生成文章结构：

```python
from scripts.apply_template import ArticleTemplate

# 加载自定义模板
template = ArticleTemplate()
template.load_config("custom_template.json")

# 生成文章结构
content = {
    "title": "我的文章标题",
    # ... 其他章节内容
}
article = template.generate_structure(content)
```

## 模板设计原则

### 1. 清晰的结构
- 章节类型命名要明确
- 标题文字要准确
- 层次关系要清晰

### 2. 灵活的段落数量
- 设置合理的 min/max 范围
- 允许根据内容调整
- 避免过于死板

### 3. 支持子章节
- 长篇文章应允许子章节
- 使用 `allow_subsections: true`
- 提供嵌套结构能力

### 4. 必要性标记
- 核心章节标记为 `required: true`
- 可选章节允许跳过
- 提供灵活性

### 5. 格式化支持
- 设置合适的标题级别
- 保持一致的格式风格
- 便于后续 Word 导出

## 高级配置示例

### 带图片提示的模板

```json
{
  "sections": [
    {
      "type": "title",
      "heading_level": 1,
      "required": true,
      "image_before": true
    },
    {
      "type": "introduction",
      "heading_level": 2,
      "heading_text": "引言",
      "min_paragraphs": 1,
      "max_paragraphs": 2,
      "image_suggestion": "此处可插入配图"
    }
  ]
}
```

### 多级嵌套模板

```json
{
  "sections": [
    {
      "type": "title",
      "heading_level": 1,
      "required": true
    },
    {
      "type": "main_content",
      "heading_level": 2,
      "heading_text": "主要内容",
      "min_paragraphs": 3,
      "max_paragraphs": 5,
      "allow_subsections": true,
      "subsection_levels": [3, 4]
    }
  ]
}
```

## 常见问题

### Q: 如何修改预设模板？
A: 导出预设模板，修改 JSON 配置，然后保存为自定义模板。

### Q: 如何处理不固定数量的章节？
A: 使用数组内容，例如 `content: ["段落1", "段落2", "段落3"]`

### Q: 如何添加作者信息？
A: 在标题章节后添加一个专门的作者章节类型。

### Q: 模板支持多语言吗？
A: 模板配置中的文字可以任意语言，但字段名必须是英文。

## 最佳实践

1. **保持简洁**：章节数量控制在 5-10 个之间
2. **命名规范**：使用英文小写和下划线，如 `main_content`
3. **版本控制**：为不同版本的模板命名区分
4. **文档记录**：为每个模板添加说明文档
5. **测试验证**：在正式使用前测试模板生成效果
