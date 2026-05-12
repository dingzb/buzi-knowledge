---
name: buzi-document-parser
description: 将用户指定的外部文件拷贝到 00_sources（时间戳命名防重名），使用 markitdown 解析为 Markdown
---

# Buzi Document Parser Skill

这个 skill 负责把用户指定的外部资料文件拷贝到知识库并转换为可追溯的 Markdown 文档。

## 适用场景

当用户要求：

- 解析文档
- 导入资料
- 指定 PPT/PDF/Word 等文件并构建知识库
- 把教学资料转成 Markdown

优先使用本 skill。

## 执行方式

用户指定外部文件路径（不在 knowledge-base 内），脚本会将文件以时间戳命名拷贝到 00_sources：

```bash
python .opencode/skills/buzi-document-parser/scripts/parse_document.py <external-file> --kb-root knowledge-base
```

如果是目录：

```bash
python .opencode/skills/buzi-document-parser/scripts/parse_document.py <external-dir> --kb-root knowledge-base
```

## 依赖

优先使用：

```bash
pip install "markitdown[all]"
```

如果 markitdown 不可用，应明确提示用户安装，不要伪造解析结果。

## 输出

每个源文件写入：

```text
knowledge-base/00_sources/<timestamp-slug>/
  source.md
  summary.md
  metadata.json
  original/<timestamp-slug>.ext      ← 时间戳命名，避免重名
```

同时写入 `knowledge-base/buzi.db`，记录原始路径、文件名、hash、解析时间等。

## 解析原则

- 文件须由用户指定外部路径，不允许直接在 00_sources 中上传。
- 拷贝后的文件使用时间戳命名（如 `20260512T143022.pptx`），避免重名。
- 保留来源路径、文件 hash、解析时间。
- `source.md` 保存完整解析结果。
- `summary.md` 保存一个粗略摘要，后续可由 LLM 优化。
- 不要把 `00_sources` 当成最终知识库。
