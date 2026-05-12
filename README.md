# Buzi OpenCode Kit v0.1

这是一个用于 Buzi 教师个人知识库的 OpenCode agent + skill 模板。

## 结构

```text
.opencode/
  agents/
    buzi.md
  skills/
    buzi-document-parser/
      SKILL.md
      scripts/parse_document.py
    buzi-kb-builder/
      SKILL.md
      scripts/build_kb.py
    buzi-index-updater/
      SKILL.md
      scripts/update_index.py
    buzi-doc-generator/
      SKILL.md
      scripts/generate_document.py

knowledge-base/
  00_sources/
  10_assets/
  20_knowledge/
  30_memory/
  40_generation/
  index/
```

## 安装依赖

```bash
pip install "markitdown[all]"
```

## 最小运行流程

### 1. 解析文档

```bash
python .opencode/skills/buzi-document-parser/scripts/parse_document.py ./uploads --kb-root knowledge-base
```

也可以处理单个文件：

```bash
python .opencode/skills/buzi-document-parser/scripts/parse_document.py ./uploads/demo.pptx --kb-root knowledge-base
```

### 2. 构建轻量知识条目

```bash
python .opencode/skills/buzi-kb-builder/scripts/build_kb.py --kb-root knowledge-base
```

### 3. 更新索引

```bash
python .opencode/skills/buzi-index-updater/scripts/update_index.py --kb-root knowledge-base
```

### 4. 生成文档草稿

```bash
python .opencode/skills/buzi-doc-generator/scripts/generate_document.py --type lesson-plan --topic "牛顿运动定律" --kb-root knowledge-base
```

## 在 OpenCode 中使用

进入项目目录后，使用 `buzi` agent。它会优先调用以下 skills：

- `buzi-document-parser`
- `buzi-kb-builder`
- `buzi-index-updater`
- `buzi-doc-generator`

## 设计原则

- Skill 自包含：每个 skill 自己带 `scripts/`。
- 前期重点使用 markitdown，先跑通完整闭环。
- 不把 `00_sources` 当最终知识库。
- `20_knowledge` 作为可复用知识层。
- `30_memory` 用于沉淀教师个人经验。
- `40_generation` 用于保存生成结果和后续反馈。
