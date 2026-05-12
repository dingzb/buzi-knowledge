---
name: buzi-doc-generator
description: 基于 Buzi 知识库生成教案、课件大纲、试题和讲义草稿，并写入 40_generation，同时记录到 buzi.db
---

# Buzi Doc Generator Skill

这个 skill 负责生成教学文档草稿。

## 执行方式

```bash
python .opencode/skills/buzi-doc-generator/scripts/generate_document.py --type lesson-plan --topic "主题" --kb-root knowledge-base
```

支持类型：

- `lesson-plan`
- `slide-outline`
- `questions`
- `handout`

## v0.1 策略

当前脚本生成模板化草稿，并自动引用知识库索引中的相关条目。
每次生成记录到 `buzi.db`，包含类型、主题、路径和关联条目数。
复杂内容由 Buzi agent 在模板基础上继续补写。
